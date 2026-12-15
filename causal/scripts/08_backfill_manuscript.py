# -*- coding: utf-8 -*-
"""Backfill the causal-inference analyses into the HCC manuscript (python-docx).

Inserts a Methods subsection, a Results subsection with Figure 9, a Figure 9
legend, and extends the single Limitations paragraph. Target paragraphs are
captured by their text before any edit, so insertion order does not rely on
fixed indices.
"""
import os
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261215.docx"
OUT = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261215_causal.docx"
FIG9 = os.path.join(ROOT, "results", "figures", "Figure9_causal_panels.png")

METHODS_HEAD = "Causal-inference analyses"
METHODS_TXT = (
    "To test whether the anchor programs had evidence beyond association, we performed a "
    "prespecified sequence of Mendelian randomisation (MR), colocalisation, and mediation "
    "analyses. For forward cis-MR, independent cis-eQTL instruments for FABP5, LCN2, SLC7A11 "
    "and GPX4 were obtained from GTEx Liver (release 8; n=208) and harmonised to FinnGen "
    "release 12 HCC summary statistics (947 cases, 378,749 controls) on chromosome, position, "
    "and alleles; the lead independent cis-eQTL SNP per gene was used for the Wald ratio, with "
    "instrument strength summarised by the F statistic and direction assessed by Steiger "
    "testing. Because the four genes lie on different chromosomes and the HCC genome-wide "
    "significant loci do not overlap their cis regions, a shared-SNP multivariable MR and a "
    "reverse cis-MR were not identifiable and are not reported. Bayesian colocalisation "
    "(coloc.abf) compared eQTL and HCC association within each gene's cis window and "
    "summarised posterior probabilities PP.H0-PP.H4, with PP.H4 above 0.8 prespecified as "
    "evidence for a shared causal variant. Counterfactual mediation used g-computation with "
    "1,000 bootstrap resamples on the complete TCGA cases, with the LIPID_CORE program as "
    "exposure, the CD8_CYTOTOXIC program (lower values indicating immune exclusion) as "
    "mediator, and PFI as the time-to-event outcome, adjusting for age, sex, stage, and grade; "
    "natural direct and indirect effects and the mediated proportion were reported."
)

RESULTS_HEAD = "Causal-inference analyses did not establish independent causal effects"
R1 = (
    "Forward cis-MR provided no significant causal effect of any anchor gene on HCC. The lead "
    "independent cis-eQTL SNP yielded Wald-ratio odds ratios of 1.17 (95% CI 0.83-1.64; "
    "p=0.364) for FABP5, 1.02 (0.61-1.71; p=0.939) for LCN2, 1.11 (0.83-1.47; p=0.475) for "
    "SLC7A11, and 0.90 (0.77-1.05; p=0.186) for GPX4. Steiger tests supported the "
    "exposure-to-outcome direction for all four instruments (all p<0.001), although the "
    "outcome-side variance explained was very small. A multi-SNP panel for GPX4 returned a "
    "nominally significant inverse-variance estimate, but its ten SNPs lie within 10 kb, belong "
    "to a single SuSiE credible set, and include near-perfect proxies (r2 approximately 1); "
    "with the linkage disequilibrium unmodelled the standard independence assumption is invalid "
    "and the precision is overstated, so this is not treated as causal evidence."
)
R2 = (
    "Colocalisation did not identify a shared causal variant. PP.H4 was 0.018 for FABP5, 0.015 "
    "for LCN2, 0.107 for SLC7A11, and 0.029 for GPX4, all far below the 0.8 threshold; for GPX4 "
    "the posterior mass concentrated on an eQTL-only signal and two distinct causal variants "
    "(PP.H1 and PP.H3) rather than a shared one. These results indicate that the liver eQTL and "
    "HCC signals at these loci are not driven by the same variant."
)
R3 = (
    "Counterfactual mediation did not support the proposed lipid-to-CD8-exclusion pathway. The "
    "exposure-to-mediator coefficient was essentially null (alpha=-0.021; 95% CI -0.189 to "
    "0.107), whereas higher CD8_CYTOTOXIC was independently associated with lower progression "
    "hazard (theta_M=-0.311; -0.540 to -0.096). The natural indirect effect hazard ratio was "
    "1.007 (0.959-1.057) and the natural direct effect hazard ratio was 1.077 (0.815-1.271), "
    "neither significant; the estimated mediated proportion was 0.081 with a wide interval "
    "spanning zero (-1.472 to 1.707). The pathway therefore fails at the first step, and the "
    "bulk data do not show that the lipid program drives CD8 exclusion."
)

LEGEND_TXT = (
    "Figure 9. Causal-inference analyses. (A) Forward cis-MR Wald-ratio odds ratios with 95% "
    "CIs for the four anchor genes (GTEx Liver eQTL to FinnGen R12 HCC). (B) Bayesian "
    "colocalisation posterior probability PP.H4 against the 0.8 threshold. (C) Counterfactual "
    "mediation natural direct (NDE), natural indirect (NIE), and total (TE) hazard ratios. All "
    "analyses are interpreted as negative; no independent causal effect was established."
)

LIMIT_OLD = "The reported effects are therefore modest, endpoint-specific ecological associations"
LIMIT_NEW = (
    "Dedicated MR, colocalisation, and mediation analyses likewise yielded no significant causal "
    "effect, no shared causal variant, and no detectable indirect pathway, reinforcing that the "
    "relationships are associations rather than causal effects. The reported effects are "
    "therefore modest, endpoint-specific ecological associations"
)


def find_par(doc, predicate):
    for p in doc.paragraphs:
        if predicate(p.text):
            return p
    raise RuntimeError("anchor paragraph not found")


def add_before(target, text, style):
    p = target.insert_paragraph_before(text=text, style=style)
    return p


def main():
    doc = Document(SRC)

    # capture anchors first
    anchor_provenance = find_par(doc, lambda t: t.strip() == "Data provenance and software versions")
    anchor_discussion = find_par(doc, lambda t: t.strip() == "Discussion")
    anchor_fig8 = find_par(doc, lambda t: t.strip().startswith("Figure 8."))
    anchor_limit = find_par(doc, lambda t: LIMIT_OLD in t)

    # Methods subsection (before Data provenance)
    add_before(anchor_provenance, METHODS_HEAD, "Heading 2")
    add_before(anchor_provenance, METHODS_TXT, "Normal")

    # Results subsection (before Discussion), then image at the end
    add_before(anchor_discussion, RESULTS_HEAD, "Heading 2")
    add_before(anchor_discussion, R1, "Normal")
    add_before(anchor_discussion, R2, "Normal")
    add_before(anchor_discussion, R3, "Normal")
    pic_par = anchor_discussion.insert_paragraph_before(style="Normal")
    pic_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic_par.add_run().add_picture(FIG9, width=Inches(6.0))

    # Figure 9 legend immediately after the Figure 8 legend
    new_leg = doc.add_paragraph(LEGEND_TXT, style="Normal")
    anchor_fig8._p.addnext(new_leg._p)

    # Limitations: single paragraph, insert causal sentence
    anchor_limit.text = anchor_limit.text.replace(LIMIT_OLD, LIMIT_NEW)

    doc.save(OUT)
    print("saved", OUT)
    print("paragraphs now", len(doc.paragraphs), "tables", len(doc.tables))


if __name__ == "__main__":
    main()
