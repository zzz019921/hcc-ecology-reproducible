# -*- coding: utf-8 -*-
"""
A-2 integrate RCTD cell-type weights (17 regions, GSE281759) with spatial
program scores and test the deconvolution predictions:
  - LIPID_EXCLUSION high -> Malignant cell enriched, T cell depleted
  - LCN2_BARRIER high   -> CAF and TAM enriched
Includes pooled and per-region Spearman correlations, top/bottom-quartile
weight contrasts, patient-level aggregation, and leave-one-patient-out (LOPO)
sensitivity. All numbers are computed from the real RCTD output.
"""
import glob
import os
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
REPO = os.path.dirname(CAUSAL)
BASE = os.path.join(REPO, "results", "GSE281759")
OUT = os.path.join(BASE, "rctd_analysis")
os.makedirs(OUT, exist_ok=True)

# ---- merge RCTD weights with spot scores on (region, barcode) ----
w_frames, s_frames = [], []
for w in sorted(glob.glob(os.path.join(BASE, "rctd", "*_weights.csv"))):
    w_frames.append(pd.read_csv(w))
for s in sorted(glob.glob(os.path.join(BASE, "*_spot_scores.csv"))):
    s_frames.append(pd.read_csv(s))
weights = pd.concat(w_frames, ignore_index=True)
scores = pd.concat(s_frames, ignore_index=True)
df = weights.merge(scores, on=["region", "barcode", "patient"], how="inner")
print("merged spots:", len(df), "| regions:", df.region.nunique(),
      "| patients:", df.patient.nunique())
df.to_csv(os.path.join(OUT, "rctd_merged.csv"), index=False)

CELLTYPES = ["B cell", "CAF", "HPC-like", "Malignant cell", "T cell", "TAM",
             "TEC"]
# (program, celltype, expected sign)
TESTS = [
    ("LIPID_EXCLUSION", "Malignant cell", "+"),
    ("LIPID_EXCLUSION", "T cell", "-"),
    ("LCN2_BARRIER", "CAF", "+"),
    ("LCN2_BARRIER", "TAM", "+"),
    ("FABP5_TAM", "TAM", "+"),
]


def spearman(x, y):
    if len(x) < 5 or np.std(x) == 0 or np.std(y) == 0:
        return np.nan
    return spearmanr(x, y).statistic


# ---- pooled correlations ----
overall = []
for prog, ct, sign in TESTS:
    rho = spearman(df[prog].values, df[ct].values)
    overall.append((prog, ct, sign, rho))
pd.DataFrame(overall, columns=["program", "celltype", "expected",
                               "spearman_rho"]).to_csv(
    os.path.join(OUT, "correlation_overall.tsv"), sep="\t", index=False)

# ---- per-region correlations ----
pr_rows = []
for region, sub in df.groupby("region"):
    for prog, ct, sign in TESTS:
        pr_rows.append((region, sub.patient.iloc[0], prog, ct, sign,
                        spearman(sub[prog].values, sub[ct].values)))
pr = pd.DataFrame(pr_rows, columns=["region", "patient", "program",
                                    "celltype", "expected", "spearman_rho"])
pr.to_csv(os.path.join(OUT, "correlation_per_region.tsv"), sep="\t",
          index=False)

# ---- top vs bottom quartile weight contrasts (within region) ----
q_rows = []
for prog, ct, sign in TESTS:
    lo_all, hi_all = [], []
    for region, sub in df.groupby("region"):
        q1 = sub[prog].quantile(0.25)
        q3 = sub[prog].quantile(0.75)
        lo_all.append(sub.loc[sub[prog] <= q1, ct])
        hi_all.append(sub.loc[sub[prog] >= q3, ct])
    lo_v = np.concatenate(lo_all)
    hi_v = np.concatenate(hi_all)
    q_rows.append((prog, ct, sign, hi_v.mean(), lo_v.mean(),
                   hi_v.mean() - lo_v.mean()))
pd.DataFrame(q_rows, columns=["program", "celltype", "expected",
                              "top_quartile_mean_weight",
                              "bottom_quartile_mean_weight",
                              "difference"]).to_csv(
    os.path.join(OUT, "quartile_contrast.tsv"), sep="\t", index=False)

# ---- patient-level correlations ----
pt_rows = []
for patient, sub in df.groupby("patient"):
    for prog, ct, sign in TESTS:
        pt_rows.append((patient, prog, ct, sign,
                        spearman(sub[prog].values, sub[ct].values)))
pt = pd.DataFrame(pt_rows, columns=["patient", "program", "celltype",
                                    "expected", "spearman_rho"])
pt.to_csv(os.path.join(OUT, "patient_correlation.tsv"), sep="\t", index=False)

# ---- leave-one-patient-out pooled correlations ----
lopo_rows = []
all_patients = sorted(df.patient.unique())
for drop in all_patients:
    sub = df[df.patient != drop]
    for prog, ct, sign in TESTS:
        lopo_rows.append(("drop_" + drop, prog, ct,
                          spearman(sub[prog].values, sub[ct].values)))
lopo = pd.DataFrame(lopo_rows, columns=["left_out", "program", "celltype",
                                        "spearman_rho"])
lopo.to_csv(os.path.join(OUT, "lopo_correlation.tsv"), sep="\t", index=False)

# ---- console summary ----
print("\n=== pooled Spearman ===")
for prog, ct, sign, rho in overall:
    print(f"{prog} vs {ct}: rho={rho:.4f} (expected {sign})")
print("\n=== direction consistency across patients ===")
for prog, ct, sign in TESTS:
    vals = pt[(pt.program == prog) & (pt.celltype == ct)]["spearman_rho"].dropna()
    if sign == "+":
        ok = (vals > 0).sum()
    else:
        ok = (vals < 0).sum()
    print(f"{prog} vs {ct}: {ok}/{len(vals)} patients match expected {sign}")
print("\n=== LOPO range ===")
for prog, ct, sign in TESTS:
    vals = lopo[(lopo.program == prog) & (lopo.celltype == ct)]["spearman_rho"]
    print(f"{prog} vs {ct}: rho {vals.min():.4f} to {vals.max():.4f}")

print("\nA-2 INTEGRATION COMPLETE ->", OUT)
