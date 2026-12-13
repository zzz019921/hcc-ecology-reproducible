# -*- coding: utf-8 -*-
"""Lock the endpoint-specific ecological-association framing in the manuscript."""
from docx import Document

PATH = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261213.docx"
doc = Document(PATH)

def set_text(p, text):
    # keep first run's formatting, drop the rest
    if p.runs:
        first = p.runs[0]
        first.text = text
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
    else:
        p.add_run(text)

P13 = ("Results: TCGA-LIHC tumors resolved into immune-hot (n=64), "
"stromal/immune-excluded (n=123), and lipid-metabolic/immune-low (n=179) classes. "
"The lipid-metabolic/immune-low class had shorter progression-free survival than the "
"immune-hot class (HR 1.64, 95% CI 1.07-2.53; P=0.023). In a multivariable model, "
"lipid-rich immune exclusion was independently associated with PFS (HR 1.28, 95% CI "
"1.04-1.56; P=0.018). In CLCA, the LCN2/SPP1/CAF-linked barrier was independently "
"associated with recurrence (OR 1.72, 95% CI 1.23-2.47; P=0.002). These effects were "
"modest and endpoint-specific: the lipid program was not associated with CLCA "
"recurrence (OR 0.91, P=0.560), the barrier program was not associated with TCGA PFS "
"(HR 0.96, P=0.645), TCGA overall survival did not differ across classes, and no "
"program was independently associated with CLCA microvascular invasion. The composite "
"EcoScore was used only as a negative control and showed exploratory-level "
"discrimination (recurrence AUC 0.562; MVI AUC 0.567), with no calibration or "
"clinical-utility analysis; the five programs therefore do not constitute a unified "
"clinical risk model. In paired primary-recurrent Visium tissue, APOC1 was spatially "
"excluded from CD8/checkpoint programs, whereas LCN2 was coupled to CAF/ECM and "
"SPP1-TAM neighborhoods in recurrent tissue. Human HCC scRNA localized APOC1/SCD to "
"malignant/HPC-like compartments and showed enrichment of FABP5_TAM and "
"SLC7A11-associated myeloid programs in TAM, while LCN2 transcripts were sparse and "
"the LCN2/SPP1/CAF program was concentrated in CAF.")

P14 = ("Conclusions: HCC immune exclusion is compartmentalized. APOC1/SCD-high "
"lipid-rich, CD8-low states are associated with poor PFS, whereas LCN2/SPP1/CAF-linked "
"stromal remodeling characterizes recurrent immune barriers. These findings support a "
"two-axis ecological model and caution against collapsing molecularly distinct immune "
"barriers into a single prognostic score. The reported effects are modest and "
"endpoint-specific, and the programs do not constitute a unified, clinically validated "
"risk or recurrence-prediction model.")

P79 = ("As an exploratory discrimination check only (no calibration or "
"decision-curve/clinical-utility analysis was performed), the composite score derived "
"from TCGA PFS did not meaningfully discriminate recurrence or MVI in CLCA:")

P146 = ("HCC immune exclusion is not adequately represented by one continuous score. "
"APOC1/SCD-high lipid-rich, CD8-low states are associated with poor PFS, whereas "
"LCN2/SPP1/CAF-linked stromal remodeling characterizes recurrent immune barriers. "
"Human single-cell and multi-region spatial data refine these axes by separating "
"gene-level expression from program-level ecology, which is now reproduced across 17 "
"regions from four patients. Multiplex tissue imaging and perturbation experiments "
"remain the next requirements for causal and clinically actionable interpretation. "
"These are modest, endpoint-specific ecological associations, not a unified "
"prognostic or recurrence-prediction model suitable for standalone clinical use.")

targets = {
    "Results: TCGA-LIHC tumors resolved": P13,
    "Conclusions: HCC immune exclusion is compartmentalized": P14,
    "The composite score derived from TCGA PFS did not discriminate": P79,
    "HCC immune exclusion is not adequately represented": P146,
}

done = set()
for p in doc.paragraphs:
    for prefix, newtext in targets.items():
        if prefix in done:
            continue
        if p.text.startswith(prefix):
            set_text(p, newtext)
            done.add(prefix)

missing = set(targets) - done
if missing:
    raise RuntimeError("not found: " + ", ".join(missing))

doc.save(PATH)
print("updated", len(done), "paragraphs")
