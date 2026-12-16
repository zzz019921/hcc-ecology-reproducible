# -*- coding: utf-8 -*-
"""Synchronize title/abstract/body with the graded evidence: primary lipid
axis + heterogeneous secondary LCN2 state; frame the small-k pooling as a
multi-cohort robustness synthesis; narrow predictive/causal claims. All
numbers are reused from verified outputs; no new data are generated."""
import os

from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
NEWCHAT = os.path.dirname(os.path.dirname(CAUSAL))
SRC = os.path.join(NEWCHAT, "HCC_SCI_Manuscript_Meta_20261216.docx")
OUT = os.path.join(NEWCHAT, "HCC_SCI_Manuscript_Meta_Revised_20261216.docx")

doc = Document(SRC)


def find_para(prefix):
    hits = [p for p in doc.paragraphs
            if p.text.strip().startswith(prefix)]
    if len(hits) != 1:
        raise RuntimeError(f"anchor x{len(hits)}: {prefix}")
    return hits[0]


def replace_text(prefix, text):
    p = find_para(prefix)
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    p.add_run(text)


# ------------------------------------------------------------- Title
replace_text(
    "Compartmentalized ecological states rather than a single immune-evasion",
    "A primary lipid-exclusion axis and a heterogeneous LCN2/SPP1/CAF stromal "
    "state define compartmentalized ecological landscapes in hepatocellular "
    "carcinoma")

# ------------------------------------------------------------- Abstract Results
replace_text(
    "Results: TCGA-LIHC resolved into three",
    "Results: TCGA-LIHC resolved into three immune-metabolic classes. In the "
    "independent CLCA cohort, LCN2_BARRIER remained associated with recurrence "
    "after correction (OR 1.72, 95% CI 1.23-2.47; q=0.01), while spatially APOC1 "
    "was negatively associated with CD8-exhaustion programs (rho=-0.456) and "
    "this structure reproduced across 17 Visium regions from four patients; "
    "human single-cell data localized the programs to their cellular "
    "compartments, and CRISPR screens identified GPX4 as a strong "
    "cell-autonomous dependency in 15 of 25 HCC lines (60%). A multi-cohort "
    "robustness synthesis across GSE14520, GSE76427 and GSE10141 then graded "
    "these findings: the lipid-exclusion program pooled with concordant "
    "direction and low heterogeneity (OS HR 1.234, P=0.041; RFS HR 1.272, "
    "P=0.011), whereas the LCN2 barrier pooled near the null with high "
    "heterogeneity (I-squared about 72%), marking it as cohort- and possibly "
    "etiology-specific rather than a universal recurrence axis. Adjusted and "
    "incremental-prediction estimates were attenuated and non-significant, so "
    "the states describe biological associations rather than a validated "
    "patient-stratification or prediction tool.")

# ------------------------------------------------------------- Abstract Conclusions
replace_text(
    "Conclusions: HCC immune exclusion is organized",
    "Conclusions: HCC immune exclusion is organized into compartmentalized "
    "ecological states built around a primary, externally robust lipid-exclusion "
    "axis and a secondary, heterogeneous LCN2/SPP1/CAF stromal state. The "
    "evidence supports ecological associations that require protein-level and "
    "functional validation, not one universal immune-evasion marker or a "
    "ready-to-use clinical predictor.")

# ------------------------------------------------------------- Methods heading/body
replace_text("Multi-cohort meta-analysis and incremental prediction",
             "Multi-cohort robustness synthesis and incremental prediction")
replace_text(
    "The frozen programs and their prespecified directions were evaluated",
    "The frozen programs and their prespecified directions were evaluated "
    "without re-selection in three independent HCC tumor cohorts (GSE14520, "
    "GSE76427, GSE10141). Per-one-standard-deviation Cox hazard ratios were "
    "estimated within each cohort and combined on the log scale using "
    "inverse-variance random-effects (DerSimonian-Laird) and fixed-effects "
    "pooling, with Cochran Q, tau-squared, and I-squared describing "
    "between-cohort variation. Because each endpoint rested on only two or "
    "three cohorts, random-effects estimates and I-squared are imprecise and "
    "unstable; this step is therefore framed as a multi-cohort robustness "
    "synthesis rather than a formal meta-analysis, with fixed-effects results "
    "reported as a sensitivity reference. Hierarchical models added age and sex "
    "(M1) and then clinical stage (M2). Incremental prediction over a clinical "
    "base model (age + sex + stage) was assessed by Harrell C-index, "
    "time-dependent ROC AUC, and continuous NRI and IDI with perturbation "
    "confidence intervals. Required event counts and achievable power were "
    "derived from the Schoenfeld sample-size formula. GSE140901 was excluded "
    "because its NanoString panel covered the focal programs inadequately "
    "(LIPID 1/7, GPX4 0/7).")

# ------------------------------------------------------------- Results heading/body
replace_text(
    "Multi-cohort meta-analysis supports a robust lipid axis",
    "Multi-cohort robustness synthesis supports a primary lipid axis but not a "
    "barrier axis")
replace_text(
    "Pooling the three independent cohorts showed that LIPID_EXCLUSION",
    "Combining the three independent cohorts showed that LIPID_EXCLUSION "
    "retained directionally consistent, low-heterogeneity prognostic "
    "information. The random-effects pooled HR was 1.234 (95% CI 1.009-1.509; "
    "P=0.041; I-squared=12.3%) for OS and 1.272 (95% CI 1.056-1.532; P=0.011; "
    "I-squared=17.5%) for RFS; fixed-effects estimates gave the same "
    "conclusion. In contrast, LCN2_BARRIER did not combine to a detectable "
    "effect: OS HR 1.008 (95% CI 0.705-1.440; P=0.97; I-squared=72.6%; "
    "Cochran Q P=0.026) and RFS HR 1.099 (P=0.55; I-squared=71.4%), with "
    "GSE14520 positive but GSE76427 and GSE10141 reversed. With only two to "
    "three cohorts per endpoint, these pooled estimates and I-squared values "
    "should be read as a robustness summary rather than precise meta-analytic "
    "quantities.")
replace_text(
    "Power analysis distinguished two different reasons for non-significance",
    "Power analysis distinguished two different reasons for non-significance. "
    "The univariable LIPID RFS analysis already reached approximately 80% "
    "power at 135 events (OS 60% at 110 events), whereas 80% power for the "
    "adjusted models would require roughly 457-885 events. For LCN2_BARRIER, "
    "the observed effect was itself near the null, so achievable power was "
    "only 0.03-0.19 and enlarging the sample would estimate a near-unit HR "
    "more precisely rather than reveal a hidden association. The strongest "
    "signals concentrated in the HBV-majority cohort, which is consistent with "
    "but does not establish an etiology-dependent effect, because platform, "
    "treatment era, stage, and follow-up also differ across the cohorts.")

# ------------------------------------------------------------- Figure legends
replace_text(
    "Figure 12. Multi-cohort random-effects meta-analysis",
    "Figure 12. Multi-cohort robustness synthesis using random-effects pooling "
    "(univariable). Per-cohort and pooled hazard ratios for OS and RFS are "
    "shown for LIPID_EXCLUSION and LCN2_BARRIER, with I-squared and Cochran Q "
    "summarizing variation; given the two-to-three-cohort size, these "
    "heterogeneity statistics are descriptive rather than definitive.")
replace_text(
    "Figure 12. Random-effects meta-analysis across the independent HCC cohort",
    "Figure 12. Multi-cohort robustness synthesis across the independent HCC "
    "cohorts (univariable). Left column, LIPID_EXCLUSION: cohort estimates are "
    "concordant and combine to significant OS and RFS hazards with low "
    "I-squared. Right column, LCN2_BARRIER: cohort directions diverge and the "
    "pooled estimates are near unity with high heterogeneity, which is "
    "interpreted descriptively given the small number of cohorts.")

# ------------------------------------------------------------- Discussion
replace_text(
    "The multi-cohort synthesis therefore organizes the two axes",
    "The multi-cohort synthesis therefore organizes the two axes into a "
    "primary and a secondary ecological state rather than two equally strong "
    "clinical markers. The lipid-exclusion program is the only axis that "
    "combines across cohorts with concordant direction and low heterogeneity, "
    "whereas the LCN2 barrier is cohort- and endpoint-specific. Its stronger "
    "signal in the HBV-majority cohort raises, but does not test, the "
    "possibility of etiology dependence; because platform, treatment era, "
    "stage, and follow-up differ as well, resolving this question needs "
    "prospective, etiology-balanced cohorts rather than additional retrospective "
    "data mining.")

# ------------------------------------------------------------- Limitations
replace_text(
    "Two distinct mechanisms underlie the non-significant estimates",
    "Two distinct mechanisms underlie the non-significant estimates and should "
    "not be conflated: adjusted models are limited by event counts (80% power "
    "would require several hundred additional events), whereas the LCN2 barrier "
    "shows an observed effect near the null that sample size alone is unlikely "
    "to resolve. The available NanoString cohort could not be used because its "
    "787-gene panel covers only a minority of the focal metabolic and stromal "
    "programs, and the apparent etiology dependence (HBV versus non-HBV "
    "cohorts) is based on a small number of cohorts and may itself reflect "
    "treatment, stage, or platform differences rather than a causal etiologic "
    "effect. Finally, the two-to-three-cohort synthesis is too small for stable "
    "random-effects estimation or reliable I-squared, so it is presented as a "
    "multi-cohort robustness check rather than a formal meta-analysis, and the "
    "remaining platform, treatment-era, and endpoint differences cannot be "
    "fully separated from biology with the available data.")

# ------------------------------------------------------------- Conclusions section
replace_text(
    "HCC immune exclusion is organized into compartmentalized ecological states, not",
    "HCC immune exclusion is organized into compartmentalized ecological states, "
    "not a single continuous axis. A lipid-rich CD8-low state tracks progression "
    "and is the primary axis that remains robust across external cohorts, while "
    "the LCN2/SPP1/CAF stromal state is associated with recurrence in CLCA "
    "(q=0.01) but pools near the null across cohorts and is therefore treated "
    "as a heterogeneous secondary state. These associations are modest and "
    "hypothesis-generating rather than causal or predictive. Keeping the states "
    "separate explains why a composite score fails and why single-gene proxies "
    "mislead. External CRISPR dependency positions GPX4 as a cell-autonomous "
    "target, whereas the other anchors mark multicellular programs requiring "
    "multiplex imaging and perturbation. The framework is therefore a method "
    "for separating tumor-cell vulnerabilities from microenvironment states, "
    "with protein-level and functional validation rather than further data "
    "mining as the next step.")

# ------------------------------------------------------------- Table S7 title
replace_text("Table S7. Multi-cohort random- and fixed-effects meta-analysis.",
             "Table S7. Multi-cohort robustness synthesis: random- and "
             "fixed-effects pooling.")

doc.save(OUT)
print("saved:", OUT)
