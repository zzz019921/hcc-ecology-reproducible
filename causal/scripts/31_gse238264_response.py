# -*- coding: utf-8 -*-
"""
A-4 treatment-response analysis in GSE238264 (neoadjuvant cabozantinib +
nivolumab; 7 Visium patients: 4 responders R, 3 non-responders NR).
Check gene coverage, score FABP5_TAM / LCN2_BARRIER / LIPID_CORE per spot,
then compare R vs NR at the PATIENT level (the independent unit; n=4 vs 3)
with an exact Mann-Whitney test, plus within-patient standardized spot
distributions as descriptive support. No pseudo-replication inference.
"""
import glob
import os
import numpy as np
import h5py
from scipy.sparse import csc_matrix
from scipy.stats import mannwhitneyu

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASE = os.path.join(ROOT, "data", "gse238264", "extracted")
OUT = os.path.join(ROOT, "results", "gse238264")
os.makedirs(OUT, exist_ok=True)

PROGRAMS = {
    "FABP5_TAM": ["FABP5", "SPP1", "TREM2", "APOE", "C1QA", "C1QB", "C1QC",
                  "FOLR2", "CD163", "MRC1"],
    "LCN2_BARRIER": ["LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                     "TGFB1", "LOX", "MMP2"],
    "LIPID_CORE": ["APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1",
                   "AKR1B10"],
}

h5_paths = sorted(glob.glob(os.path.join(BASE, "*", "*",
                                         "filtered_feature_bc_matrix.h5")))
print("patients found:", len(h5_paths))

spot_rows = []
patient_means = {}
coverage = []

for h5 in h5_paths:
    patient = os.path.basename(os.path.dirname(h5))          # e.g. HCC1R
    response = "R" if patient.endswith("R") and not patient.endswith("NR") else "NR"
    with h5py.File(h5, "r") as f:
        g = f["matrix"]
        data = g["data"][:]
        indices = g["indices"][:]
        indptr = g["indptr"][:]
        shape = tuple(g["shape"][:])
        genes = np.array([x.decode() for x in g["features"]["name"][:]])
        barcodes = np.array([x.decode() for x in g["barcodes"][:]])
    mat = csc_matrix((data, indices, indptr), shape=shape)   # genes x spots
    n_spots = mat.shape[1]
    lib = np.asarray(mat.sum(axis=0)).ravel().astype(float)
    safe_lib = np.where(lib > 0, lib, 1.0)

    scores = {}
    for pname, pgenes in PROGRAMS.items():
        row_idx = [i for i, gn in enumerate(genes) if gn in pgenes]
        present = [genes[i] for i in row_idx]
        missing = [gn for gn in pgenes if gn not in present]
        coverage.append((patient, response, pname, len(present), len(pgenes),
                         ",".join(missing)))
        sub = mat[row_idx, :].toarray().astype(float)        # k x spots
        lognorm = np.log1p(sub / safe_lib[None, :] * 10000.0)
        scores[pname] = lognorm.mean(axis=0) if row_idx else np.zeros(n_spots)

    for j, bc in enumerate(barcodes):
        spot_rows.append((patient, response, bc,
                          scores["FABP5_TAM"][j],
                          scores["LCN2_BARRIER"][j],
                          scores["LIPID_CORE"][j]))
    patient_means[patient] = (response, {p: float(scores[p].mean())
                                         for p in PROGRAMS})

# ---- gene coverage table ----
with open(os.path.join(OUT, "gene_coverage.tsv"), "w", encoding="utf-8") as fh:
    fh.write("patient\tresponse\tprogram\tgenes_present\tgenes_total\tmissing\n")
    for c in coverage:
        fh.write("\t".join(map(str, c)) + "\n")

# ---- spot-level table ----
with open(os.path.join(OUT, "spot_scores.tsv"), "w", encoding="utf-8") as fh:
    fh.write("patient\tresponse\tbarcode\tFABP5_TAM\tLCN2_BARRIER\tLIPID_CORE\n")
    for r in spot_rows:
        fh.write("%s\t%s\t%s\t%.6f\t%.6f\t%.6f\n" % r)

# ---- patient-level comparison (independent unit) ----
patients_sorted = sorted(patient_means)
R_pts = [p for p in patients_sorted if patient_means[p][0] == "R"]
NR_pts = [p for p in patients_sorted if patient_means[p][0] == "NR"]

with open(os.path.join(OUT, "patient_response_comparison.tsv"), "w",
          encoding="utf-8") as fh:
    fh.write("program\tR_mean\tNR_mean\tR_min\tR_max\tNR_min\tNR_max\t"
             "MW_U\tMW_p_exact\tdirection\n")
    for pname in PROGRAMS:
        Rv = np.array([patient_means[p][1][pname] for p in R_pts])
        NRv = np.array([patient_means[p][1][pname] for p in NR_pts])
        U, pval = mannwhitneyu(Rv, NRv, alternative="two-sided",
                                method="exact")
        direction = "R>NR" if Rv.mean() > NRv.mean() else "NR>R"
        fh.write("%s\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\t%.6f\t%.1f\t%.6f\t%s\n"
                 % (pname, Rv.mean(), NRv.mean(), Rv.min(), Rv.max(),
                    NRv.min(), NRv.max(), U, pval, direction))
        print(f"{pname}: R mean {Rv.mean():.4f} {[round(x,3) for x in Rv]} | "
              f"NR mean {NRv.mean():.4f} {[round(x,3) for x in NRv]} | "
              f"exact MW p={pval:.4f} ({direction})")

# ---- within-patient standardized spot distributions (descriptive) ----
import pandas as pd
df = pd.DataFrame(spot_rows, columns=["patient", "response", "barcode",
                                      "FABP5_TAM", "LCN2_BARRIER", "LIPID_CORE"])
for col in ["FABP5_TAM", "LCN2_BARRIER", "LIPID_CORE"]:
    df[col + "_z"] = df.groupby("patient")[col].transform(
        lambda x: (x - x.mean()) / x.std(ddof=0) if x.std(ddof=0) > 0 else 0.0)
df.to_csv(os.path.join(OUT, "spot_scores_within_patient_z.tsv"),
          sep="\t", index=False)

print("A-4 RESPONSE ANALYSIS COMPLETE ->", OUT)
