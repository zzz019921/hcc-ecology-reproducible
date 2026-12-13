# -*- coding: utf-8 -*-
"""Four-endpoint forest plot from real, retained bulk estimates.

Panels: TCGA PFI (HR), TCGA OS (HR), CLCA recurrence (OR), CLCA MVI (OR).
TCGA estimates are per-program adjusted Cox (AGE + SEX + STAGE + GRADE);
CLCA estimates are per-program adjusted logistic (AGE + SEX + TUMOR_PURITY).
Filled markers: P<0.05; open markers: non-significant.
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BULK = os.path.join(ROOT, "results", "bulk")
PROGS = ["LIPID_EXCLUSION", "FABP5_TAM", "LCN2_BARRIER",
         "SLC7A11_MYELOID", "GPX4_REDOX"]

pfs = pd.read_csv(os.path.join(BULK, "tcga_pfs_univariable.tsv"), sep="\t")
oss = pd.read_csv(os.path.join(BULK, "tcga_os_univariable.tsv"), sep="\t")
clca = pd.read_csv(os.path.join(BULK, "clca_logistic.csv"))
rec = clca[clca.outcome == "recurrence"].copy()
mvi = clca[clca.outcome == "MVI_binary"].copy()

# canonical long table
def to_long(df, cohort, endpoint, metric, nlabel):
    d = df[df.component.isin(PROGS)].copy()
    d["cohort"], d["endpoint"], d["metric"] = cohort, endpoint, metric
    d["n_label"] = nlabel
    return d[["cohort", "endpoint", "metric", "component",
              "HR" if "HR" in d else "OR", "lower95", "upper95", "p", "n_label"]]

frames = [
    to_long(pfs, "TCGA", "PFI", "HR", "n=342, 162 events"),
    to_long(oss, "TCGA", "OS", "HR", "n=342, 115 events"),
    to_long(rec.rename(columns={"OR": "HR"}), "CLCA", "Recurrence", "OR",
            "n=184, 81 events"),
    to_long(mvi.rename(columns={"OR": "HR"}), "CLCA", "MVI", "OR",
            "n=238, 130 positive"),
]
alltab = pd.concat(frames, ignore_index=True)
alltab.to_csv(os.path.join(ROOT, "results", "endpoint_effects.csv"), index=False)

panels = [
    ("TCGA PFI (hazard ratio)", pfs),
    ("TCGA OS (hazard ratio)", oss),
    ("CLCA recurrence (odds ratio)", rec),
    ("CLCA MVI (odds ratio)", mvi),
]

fig, axes = plt.subplots(2, 2, figsize=(12, 9))
y = list(range(len(PROGS)))[::-1]

for ax, (title, df) in zip(axes.ravel(), panels):
    d = df.set_index("component").reindex(PROGS)
    point = d["HR"] if "HR" in d else d["OR"]
    for yi, comp in zip(y, PROGS):
        est, lo, hi, pv = point[comp], d.loc[comp, "lower95"], d.loc[comp, "upper95"], d.loc[comp, "p"]
        sig = pv < 0.05
        color = "#1f4e79" if sig else "#7f7f7f"
        ax.plot([lo, hi], [yi, yi], color=color, lw=2)
        ax.plot(est, yi, marker="o", ms=9,
                mfc=color if sig else "white", mec=color, mew=1.8)
    ax.axvline(1.0, color="black", ls="--", lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels(PROGS)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.grid(axis="x", ls=":", alpha=0.5)
    ax.set_xlabel("effect per 1 SD (95% CI)")

fig.suptitle("Endpoint-specific clinical associations (no unified risk model)",
             fontsize=14, fontweight="bold")
fig.tight_layout(rect=[0, 0, 1, 0.97])
out = os.path.join(ROOT, "results", "figures", "endpoint_forest.png")
fig.savefig(out, dpi=300, bbox_inches="tight")
print("saved", out)
print(alltab.to_string(index=False))
