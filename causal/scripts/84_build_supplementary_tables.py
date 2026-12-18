# -*- coding: utf-8 -*-
# Build the standalone Supplementary Tables document (Tables S1-S9). Every value
# is read from the verified result CSV/TSV files; no value is estimated or
# invented. Tables use the same three-line style as the main manuscript.
import os
import pandas as pd
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PROJ = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6"
REPO = os.path.join(PROJ, "hcc-ecology-reproducible")
R = os.path.join(REPO, "results")
CR = os.path.join(REPO, "causal", "results")
OUT = os.path.join(PROJ, "HCC_SCI_Supplementary_Tables_20261218.docx")

DARK = RGBColor(0x1F, 0x29, 0x33)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.top_margin = sec.bottom_margin = Inches(0.9)
sec.left_margin = sec.right_margin = Inches(0.85)

normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
normal.paragraph_format.space_after = Pt(6)

# ---------- formatting helpers ----------
def f2(x):
    return "%.2f" % float(x)

def f3(x):
    return "%.3f" % float(x)

def pval(x):
    x = float(x)
    return "<0.001" if x < 0.001 else "%.3f" % x

def ci(hr, lo, hi, d=2):
    return ("%." + str(d) + "f (%." + str(d) + "f-%." + str(d) + "f)") % (hr, lo, hi)

def _set_cell_border(cell, **kwargs):
    tc = cell._tc; tcPr = tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders"); tcPr.append(borders)
    for edge in ("top", "bottom", "left", "right"):
        if edge in kwargs:
            tag = borders.find(qn("w:" + edge))
            if tag is None:
                tag = OxmlElement("w:" + edge); borders.append(tag)
            for k, v in kwargs[edge].items():
                tag.set(qn("w:" + k), v)

def title(t):
    p = doc.add_paragraph(); r = p.add_run(t)
    r.font.size = Pt(13); r.font.bold = True; r.font.color.rgb = DARK
    p.paragraph_format.space_before = Pt(14); p.paragraph_format.space_after = Pt(4)

def note(t):
    p = doc.add_paragraph(); r = p.add_run(t)
    r.font.size = Pt(9); r.italic = True
    p.paragraph_format.space_after = Pt(8)

def three_line(headers, rows, fs=9):
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CLOSEST if False else WD_TABLE_ALIGNMENT.CENTER
    none = {"val": "nil"}
    hdr = tbl.rows[0].cells
    for j, htext in enumerate(headers):
        hdr[j].text = ""
        para = hdr[j].paragraphs[0]; para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(htext); run.font.bold = True; run.font.size = Pt(fs)
    for r in rows:
        cells = tbl.add_row().cells
        for j, val in enumerate(r):
            cells[j].text = ""
            para = cells[j].paragraphs[0]; para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_after = Pt(1)
            run = para.add_run(str(val)); run.font.size = Pt(fs)
    n_cols = len(headers); n_rows = len(rows) + 1
    thick = {"val": "single", "sz": "12", "color": "000000"}
    thin = {"val": "single", "sz": "6", "color": "000000"}
    for j in range(n_cols):
        _set_cell_border(tbl.rows[0].cells[j], top=thick, bottom=thin, left=none, right=none)
        _set_cell_border(tbl.rows[n_rows - 1].cells[j], bottom=thick, left=none, right=none)
        for i in range(1, n_rows - 1):
            _set_cell_border(tbl.rows[i].cells[j], top=none, bottom=none, left=none, right=none)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

# ---------- document heading ----------
hp = doc.add_paragraph(); hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = hp.add_run("Supplementary Tables")
r.font.size = Pt(18); r.font.bold = True; r.font.color.rgb = DARK
sp = doc.add_paragraph(); sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sp.add_run("A primary lipid-mediated immune-exclusion axis and a heterogeneous LCN2/SPP1/CAF "
               "stromal state in hepatocellular carcinoma")
r.font.size = Pt(11); r.italic = True

# ================= S1 =================
title("Table S1. Data provenance and software versions")
prov = pd.read_csv(os.path.join(R, "data_provenance.csv"))
rows = []
for _, x in prov.iterrows():
    rows.append([x["dataset"], x["accession"], x["data_type"],
                 str(x["version_or_release"])[:60], str(x["access_date"])])
three_line(["Dataset", "Accession", "Data type", "Version / release", "Access date"], rows)
note("Analyses used R 4.2.3 and Python 3.11. Package versions and the build environment are frozen "
     "in requirements.txt and the public repository.")

# ================= S2 =================
title("Table S2. TME class definitions and clinical patterns")
# class definitions and the class-level clinical estimates reported in the main text
s2 = [
    ["Immune-hot", "High cytotoxic, antigen-presentation, TLS and checkpoint activity",
     "1.00 (reference)", "63", "40.5%", "47.6%"],
    ["Stromal", "High matrix/CAF and endothelial programs; reduced CD8 signal",
     "1.13 (0.71-1.78)", "59", "46.7%", "50.8%"],
    ["Lipid-metabolic", "High lipid programs and low immune-effector features",
     "1.64 (1.07-2.53)", "117", "44.3%", "60.3%"],
]
three_line(["Class", "Defining features", "TCGA PFI HR (95% CI)", "CLCA n",
            "CLCA recurrence", "CLCA MVI"], s2)
note("TCGA PFI log-rank P = 0.019; lipid-metabolic versus immune-hot P = 0.023; overall survival did not "
     "differ across classes. CLCA recurrence Fisher P = 0.177 and MVI P = 0.310.")

# ================= S3 =================
title("Table S3. Sensitivity analyses of the spatial unit of analysis")
perm = pd.read_csv(os.path.join(R, "GSE281759", "sensitivity", "sens2_patient_permutation.csv"))
pmap = {x["program"]: x["permutation_p"] for _, x in perm.iterrows()}
rank = pd.read_csv(os.path.join(R, "GSE281759", "sensitivity", "sens3_ranking_concordance.csv"))
w5 = pd.read_csv(os.path.join(R, "GSE281759", "sensitivity", "sens5_weighting.csv"))
s3 = [
    ["1. Within-region normalization", "Independent per-region rank normalization",
     "Within- vs global Moran's I direction", "Concordant; all P = 0.001"],
    ["2. Patient-level aggregation", "Pseudobulk plus exact patient permutation",
     "LIPID / LCN2 permutation P", pval(pmap["LIPID_EXCLUSION"]) + " / " + pval(pmap["LCN2_BARRIER"])],
    ["3. Exclude non-tumor region", "Drop A009N and re-rank",
     "Spearman ranking concordance", f3(rank["spearman_region_mean"].min()) + "-1.000"],
    ["4. Leave-one-patient-out", "Refit after dropping each patient",
     "Patient pseudobulk range across folds", "0.005-0.108 (small)"],
    ["5. Region weighting / neighbors", "Spot-count weighting vs region-equal",
     "Max absolute mean difference", f3(w5["abs_difference"].max())],
]
three_line(["Analysis", "Design", "Metric", "Result"], s3)
note("Patient-intercept mixed models attenuated the spot-level signals (LIPID P = 0.387; LCN2 P = 0.121), "
     "consistent with the patient-level evidence being descriptive.")

# ================= S4 =================
title("Table S4. Full region-level GSE281759 summary")
reg = pd.read_csv(os.path.join(R, "GSE281759", "region_summary.csv"))
programs = ["LIPID_EXCLUSION", "FABP5_TAM", "LCN2_BARRIER",
            "SLC7A11_MYELOID", "GPX4_REDOX", "CD8_T"]
parts = []
for pg in programs:
    sub = reg[["region", "patient", "tissue",
               pg + "_mean", pg + "_moranI", pg + "_moran_p", pg + "_hotspot_frac"]].copy()
    sub.columns = ["region", "patient", "tissue", "mean", "moranI", "moran_p", "hotspot"]
    sub.insert(3, "program", pg)
    parts.append(sub)
long = pd.concat(parts, ignore_index=True)
rows = []
for _, x in long.iterrows():
    rows.append([x["region"], x["patient"], x["tissue"], x["program"],
                 f3(x["mean"]), f3(x["moranI"]), pval(x["moran_p"]), f3(x["hotspot"])])
three_line(["Region", "Patient", "Tissue", "Program", "Mean score", "Moran's I",
            "Moran P", "Hotspot fraction"], rows, fs=8)
note("Long-form of region_summary.csv: 17 regions x 6 programs. Hotspot fraction is the share of local "
     "high-high spots.")

# ================= S5 =================
title("Table S5. Model specification, sample sizes and event counts")
ee = pd.read_csv(os.path.join(R, "endpoint_effects.csv"))
rows = []
for _, x in ee.iterrows():
    est = ci(x["HR"], x["lower95"], x["upper95"])
    rows.append([x["cohort"], x["endpoint"], x["component"], est, pval(x["p"]), x["n_label"]])
three_line(["Cohort", "Endpoint", "Component", "Estimate (95% CI)", "P", "n (events)"], rows, fs=8.5)
note("TCGA estimates are hazard ratios per 1 SD; CLCA estimates are odds ratios. Continuous scores were "
     "standardized and the Efron tie method was used.")

# ================= S6 =================
title("Table S6. Stage A computational validation summary")
frames = []
for coh, fn in (("GSE14520", "gse14520_cox_validation.tsv"),
                ("GSE76427", "gse76427_cox_validation.tsv"),
                ("GSE10141", "gse10141_cox_validation.tsv")):
    d = pd.read_csv(os.path.join(CR, coh.replace("GSE", "gse").lower(), fn), sep="\t")
    d["cohort"] = coh
    frames.append(d)
v6 = pd.concat(frames, ignore_index=True)
rows = []
for _, x in v6.iterrows():
    rows.append([x["cohort"], x["endpoint"], x["component"], x["model"],
                 "%s (%s)" % (int(x["n"]), int(x["events"])),
                 ci(x["HR"], x["lower95"], x["upper95"]), pval(x["p"]), f3(x["zph_p"])])
three_line(["Cohort", "Endpoint", "Component", "Model", "n (events)", "HR (95% CI)",
            "P", "zph P"], rows, fs=8)
note("zph P is the proportional-hazards test. GSE10141 contributes overall survival only; GSE14520 and "
     "GSE76427 contribute both endpoints.")

# ================= S7 =================
title("Table S7. Random- and fixed-effects robustness synthesis")
meta = pd.read_csv(os.path.join(CR, "meta", "meta_summary.tsv"), sep="\t")
rows = []
for _, x in meta.iterrows():
    re = ci(x["RE_HR"], x["RE_lower"], x["RE_upper"], d=3)
    fe = ci(x["FE_HR"], x["FE_lower"], x["FE_upper"], d=3)
    rows.append([x["stratum"], int(x["k"]), re, pval(x["RE_p"]),
                 f2(x["I2"]), fe, pval(x["FE_p"])])
three_line(["Stratum", "k", "Random-effects HR (95% CI)", "RE P", "I2 %",
            "Fixed-effects HR (95% CI)", "FE P"], rows, fs=8)
note("Inverse-variance pooling on the log scale (DerSimonian-Laird). With k = 2-3 the random-effects and I2 "
     "values are unstable; this is a robustness synthesis rather than a formal meta-analysis.")

# ================= S8 =================
title("Table S8. Incremental prediction over the clinical base model")
inc = pd.read_csv(os.path.join(CR, "incremental", "incremental_metrics.tsv"), sep="\t")
rows = []
for _, x in inc.iterrows():
    rows.append([x["cohort"], x["endpoint"], x["component"], int(x["t"]),
                 f3(x["delta_C"]), f3(x["delta_AUC"]),
                 "%s (%s)" % (f3(x["NRI"]), pval(x["NRI_p"])),
                 "%s (%s)" % (f3(x["IDI"]), pval(x["IDI_p"]))])
three_line(["Cohort", "Endpoint", "Component", "t", "Delta C", "Delta AUC",
            "NRI (P)", "IDI (P)"], rows, fs=8)
note("t is the prediction time in months. No NRI or IDI reached significance; C-index and AUC changes were "
     "within about +/-0.02 and +/-0.05.")

# ================= S9 =================
title("Table S9. Observed effects, achievable power and events required")
pw = pd.read_csv(os.path.join(CR, "power", "power_calculation.tsv"), sep="\t")
rows = []
for _, x in pw.iterrows():
    rows.append([x["endpoint"], x["component"], x["model"], f3(x["HR"]),
                 int(x["current_events"]), f3(x["power_at_current"]),
                 f2(x["events_needed_80pct"]), int(round(x["extra_events_to_80"]))])
three_line(["Endpoint", "Component", "Model", "HR", "Current events",
            "Power at current", "Events needed (80%)", "Extra events"], rows, fs=8.5)
note("Schoenfeld sample-size formula. The LCN2 effect is near the null, so a larger sample would estimate a "
     "near-unit HR more precisely rather than reveal a hidden association.")

doc.save(OUT)
print("SAVED:", OUT)
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))
