# -*- coding: utf-8 -*-
"""Backfill the Stage A manuscript with multi-cohort meta, incremental and power
results (real outputs). Inserts Methods/Results sections, Figure 12, Tables
S7-S9, and updates Abstract/Discussion/Limitations/legends. No fabricated data."""
import os

import pandas as pd
from docx import Document
from docx.oxml import OxmlElement
from docx.shared import Inches
from docx.text.paragraph import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
NEWCHAT = os.path.dirname(os.path.dirname(CAUSAL))
SRC = os.path.join(NEWCHAT, "HCC_SCI_Manuscript_StageA_20261216.docx")
OUT = os.path.join(NEWCHAT, "HCC_SCI_Manuscript_Meta_20261216.docx")
FIG12 = os.path.join(CAUSAL, "results", "meta", "Figure12_meta_forest_2x2.png")

meta = pd.read_csv(os.path.join(CAUSAL, "results", "meta", "meta_summary.tsv"),
                   sep="\t")
inc = pd.read_csv(os.path.join(CAUSAL, "results", "incremental",
                               "incremental_metrics.tsv"), sep="\t")
pwr = pd.read_csv(os.path.join(CAUSAL, "results", "power",
                               "power_calculation.tsv"), sep="\t")

doc = Document(SRC)


def find_para(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise RuntimeError("anchor not found: " + prefix)


class Inserter:
    def __init__(self, anchor_para):
        self.cursor = anchor_para._p
        self.parent = anchor_para._parent

    def para(self, text="", style=None):
        el = OxmlElement("w:p")
        self.cursor.addnext(el)
        self.cursor = el
        p = Paragraph(el, self.parent)
        if text:
            p.add_run(text)
        if style:
            p.style = doc.styles[style]
        return p

    def element(self, el):
        self.cursor.addnext(el)
        self.cursor = el


def f3(x):
    return f"{float(x):.3f}"


def fp(x):
    x = float(x)
    return "<0.001" if x < 0.001 else f"{x:.3f}"


# ---------------------------------------------------------------- Methods
m_anchor = find_para("To relate the programs to immunotherapy response")
mi = Inserter(m_anchor)
mi.para("Multi-cohort meta-analysis and incremental prediction", "Heading 2")
mi.para("The frozen programs and their prespecified directions were evaluated "
        "without re-selection in three independent HCC tumor cohorts "
        "(GSE14520, GSE76427, GSE10141). Per-one-standard-deviation Cox "
        "hazard ratios were estimated within each cohort and pooled on the "
        "log scale using inverse-variance random-effects (DerSimonian-Laird) "
        "and fixed-effects models, with Cochran Q, tau-squared, and I-squared "
        "quantifying between-cohort heterogeneity. Hierarchical models added "
        "age and sex (M1) and then clinical stage (M2). Incremental "
        "prediction over a clinical base model (age + sex + stage) was "
        "assessed by Harrell C-index, time-dependent ROC AUC, and continuous "
        "NRI and IDI with perturbation confidence intervals. Required event "
        "counts and achievable power were derived from the Schoenfeld "
        "sample-size formula. GSE140901 was excluded because its NanoString "
        "panel covered the focal programs inadequately (LIPID 1/7, GPX4 0/7).")

# ---------------------------------------------------------------- Results
r_anchor = find_para("Figure 11. Stage A")
ri = Inserter(r_anchor)
ri.para("Multi-cohort meta-analysis supports a robust lipid axis but not a "
        "barrier axis", "Heading 2")
ri.para("Pooling the three independent cohorts showed that LIPID_EXCLUSION "
        "retained directionally consistent, low-heterogeneity prognostic "
        "information. The random-effects pooled HR was 1.234 (95% CI "
        "1.009-1.509; P=0.041; I-squared=12.3%) for OS and 1.272 (95% CI "
        "1.056-1.532; P=0.011; I-squared=17.5%) for RFS; fixed-effects "
        "estimates gave the same conclusion. In contrast, LCN2_BARRIER did "
        "not pool to a detectable effect: OS HR 1.008 (95% CI 0.705-1.440; "
        "P=0.97; I-squared=72.6%; Cochran Q P=0.026) and RFS HR 1.099 "
        "(P=0.55; I-squared=71.4%), with GSE14520 positive but GSE76427 and "
        "GSE10141 reversed.")
ri.para("After hierarchical adjustment, the pooled HRs attenuated to 1.10-1.14 "
        "and none remained significant. Incremental prediction over the "
        "clinical base model was limited: changes in C-index were mostly "
        "within plus/minus 0.02 and time-dependent AUC within plus/minus "
        "0.05, while continuous NRI and IDI were non-significant throughout "
        "(smallest P=0.108).")
ri.para("Power analysis distinguished two different reasons for non-significance. "
        "The univariable LIPID RFS analysis already reached approximately "
        "80% power at 135 events (OS 60% at 110 events), whereas 80% power "
        "for the adjusted models would require roughly 457-885 events. For "
        "LCN2_BARRIER, the observed effect was itself near the null, so "
        "achievable power was only 0.03-0.19 and enlarging the sample would "
        "estimate a near-unit HR more precisely rather than reveal a hidden "
        "association. The strongest signals concentrated in the HBV-majority "
        "cohort, consistent with an etiology-dependent effect.")
# Figure 12 image
fp_para = doc.add_paragraph()
run = fp_para.add_run()
run.add_picture(FIG12, width=Inches(6.3))
ri.element(fp_para._p)
ri.para("Figure 12. Random-effects meta-analysis across the independent HCC "
        "cohort (univariable). Left column, LIPID_EXCLUSION: cohort estimates "
        "are concordant and pool to significant OS and RFS hazards with low "
        "I-squared. Right column, LCN2_BARRIER: cohort directions diverge and "
        "the pooled estimates are near unity with high heterogeneity.")

# ---------------------------------------------------------------- Discussion
d_anchor = find_para("The immune classification also highlights endpoint heterogeneity")
di = Inserter(d_anchor)
di.para("The multi-cohort synthesis therefore organizes the two axes into a "
        "primary and a secondary ecological state rather than two equally "
        "strong clinical markers. The lipid-exclusion program is the only "
        "axis that survives external pooling with concordant direction and "
        "low heterogeneity, whereas the LCN2 barrier is cohort- and "
        "endpoint-specific. Its concentration in the HBV cohort suggests "
        "that the prognostic relevance of these ecological states may depend "
        "on underlying etiology, a hypothesis that requires prospective, "
        "etiology-balanced cohorts rather than additional retrospective "
        "data mining.")

# ---------------------------------------------------------------- Limitations
l_anchor = find_para("The independent GSE14520 associations were statistically significant")
li = Inserter(l_anchor)
li.para("Two distinct mechanisms underlie the non-significant estimates and "
        "should not be conflated: adjusted models are limited by event counts "
        "(80% power would require several hundred additional events), whereas "
        "the LCN2 barrier shows an observed effect near the null that sample "
        "size alone is unlikely to resolve. The available NanoString cohort "
        "could not be used because its 787-gene panel covers only a minority "
        "of the focal metabolic and stromal programs, and the apparent "
        "etiology dependence (HBV versus non-HBV cohorts) is based on a small "
        "number of cohorts and may itself reflect treatment, stage, or "
        "platform differences rather than a causal etiologic effect.")

# ---------------------------------------------------------------- Figure legend
lg_anchor = find_para("Figure 11. Stage A computational strengthening")
lgi = Inserter(lg_anchor)
lgi.para("Figure 12. Multi-cohort random-effects meta-analysis (univariable). "
         "Per-cohort and pooled hazard ratios for OS and RFS are shown for "
         "LIPID_EXCLUSION and LCN2_BARRIER, with I-squared and Cochran Q "
         "summarizing heterogeneity.")

# ---------------------------------------------------------------- Abstract
def replace_text(para, text):
    for r in list(para.runs):
        r._element.getparent().remove(r._element)
    para.add_run(text)

abs_r = find_para("Results: TCGA-LIHC resolved into three")
replace_text(abs_r, "Results: TCGA-LIHC resolved into three immune-metabolic "
             "classes. In an inverse-variance meta-analysis of three "
             "independent HCC cohorts (GSE14520, GSE76427, GSE10141), the "
             "lipid-exclusion program retained concordant, low-heterogeneity "
             "prognostic associations (pooled OS HR 1.234, P=0.041; RFS HR "
             "1.272, P=0.011), whereas the LCN2 barrier pooled to a near-null "
             "effect with high heterogeneity (I-squared about 72%). Adjusted "
             "and incremental-prediction estimates were attenuated and "
             "non-significant, reflecting limited event counts for the "
             "adjusted models and a near-null barrier effect rather than a "
             "single hidden biomarker.")
abs_c = find_para("Conclusions: HCC immune exclusion is organized")
replace_text(abs_c, "Conclusions: HCC immune exclusion is organized into "
             "compartmentalized ecological states, with a robust lipid-exclusion "
             "axis and a cohort-specific LCN2 barrier. The evidence supports a "
             "primary-plus-secondary ecological model rather than one universal "
             "immune-evasion marker.")

# ---------------------------------------------------------------- Tables S7-S9
last_tbl = doc.tables[len(doc.tables) - 1]  # Table S6
# anchor directly after the S6 table element
class TblCursor:
    def __init__(self, tbl):
        self.cursor = tbl._tbl
        self.parent = tbl._parent
    def para(self, text="", style=None):
        el = OxmlElement("w:p")
        self.cursor.addnext(el); self.cursor = el
        p = Paragraph(el, self.parent)
        if text: p.add_run(text)
        if style: p.style = doc.styles[style]
        return p
    def table(self, headers, data_rows):
        t = doc.add_table(rows=1, cols=len(headers))
        t.style = doc.styles["Table Professional"]
        for j, h in enumerate(headers):
            t.rows[0].cells[j].text = h
        for row in data_rows:
            cells = t.add_row().cells
            for j, v in enumerate(row):
                cells[j].text = str(v)
        self.cursor.addnext(t._tbl)
        self.cursor = t._tbl

tc = TblCursor(last_tbl)
# S7 meta
tc.para("Table S7. Multi-cohort random- and fixed-effects meta-analysis.", "Heading 2")
s7_rows = []
for _, x in meta.iterrows():
    s7_rows.append([x["stratum"], int(x["k"]),
                    f'{f3(x["RE_HR"])} ({f3(x["RE_lower"])}-{f3(x["RE_upper"])})',
                    fp(x["RE_p"]), f'{float(x["I2"]):.1f}', fp(x["Qp"]),
                    f3(x["FE_HR"]), fp(x["FE_p"])])
tc.table(["Stratum", "k", "RE HR (95% CI)", "RE P", "I2 %", "Q P",
          "FE HR", "FE P"], s7_rows)
# S8 incremental (36-month rows)
tc.para("Table S8. Incremental prediction over the clinical base model "
        "(36-month time point).", "Heading 2")
s8 = inc[inc["t"] == 36]
s8_rows = []
for _, x in s8.iterrows():
    s8_rows.append([x["cohort"], x["endpoint"], x["component"], int(x["n"]),
                    int(x["events"]), f'{float(x["delta_C"]):.3f}',
                    f'{float(x["delta_AUC"]):.3f}', f'{float(x["NRI"]):.3f}',
                    fp(x["NRI_p"]), f'{float(x["IDI"]):.3f}', fp(x["IDI_p"])])
tc.table(["Cohort", "Endpoint", "Component", "n", "Events", "Delta C",
          "Delta AUC", "NRI", "NRI P", "IDI", "IDI P"], s8_rows)
# S9 power
tc.para("Table S9. Observed effects, achievable power, and events required for "
        "80% power.", "Heading 2")
s9_rows = []
for _, x in pwr.iterrows():
    s9_rows.append([x["endpoint"], x["component"], x["model"], f3(x["HR"]),
                    int(x["current_events"]), f'{float(x["power_at_current"]):.2f}',
                    f'{float(x["events_needed_80pct"]):.1f}',
                    int(x["extra_events_to_80"])])
tc.table(["Endpoint", "Component", "Model", "HR", "Current events",
          "Power now", "Events needed", "Extra to 80%"], s9_rows)

doc.save(OUT)
print("saved:", OUT)
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))
