# -*- coding: utf-8 -*-
"""Forest plot for GSE14520 independent time-to-event validation."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results", "gse14520")
FIG = os.path.join(ROOT, "results", "gse14520", "figures")
os.makedirs(FIG, exist_ok=True)

df = pd.read_csv(os.path.join(RES, "gse14520_cox_validation.tsv"), sep="\t")
# Order: endpoint groups, component, model
order = []
for ep in ["RFS", "OS"]:
    for comp in ["LIPID_EXCLUSION", "LCN2_BARRIER"]:
        for mdl in ["univariable", "adjusted"]:
            order.append((ep, comp, mdl))
df["key"] = list(zip(df.endpoint, df.component, df.model))
df = df.set_index("key").loc[order].reset_index()

labels = [
    f"{r.endpoint} | {r.component.replace('_', ' ')} ({r.model}, n={r.n}, e={r.events})"
    for r in df.itertuples()
]
y = range(len(df))[::-1]

fig, ax = plt.subplots(figsize=(11, 6.5))
for yi, r in zip(y, df.itertuples()):
    color = "#1f77b4" if r.model == "univariable" else "#ff7f0e"
    ax.errorbar(r.HR, yi,
                xerr=[[r.HR - r.lower95], [r.upper95 - r.HR]],
                fmt="s", color=color, capsize=4, ms=7, lw=1.6)
    sig = "*" if r.p < 0.05 else ""
    ax.text(r.upper95 + 0.05, yi,
            f"HR {r.HR:.2f} ({r.lower95:.2f}-{r.upper95:.2f}), p={r.p:.3f}{sig}",
            va="center", fontsize=9)
ax.axvline(1, color="k", lw=1, ls="--")
ax.set_yticks(list(y))
ax.set_yticklabels(labels, fontsize=9)
ax.set_xlabel("Hazard ratio per 1-SD program score (95% CI)")
ax.set_title("Independent time-to-event validation, GSE14520 (tumor, log2 Affy)")
ax.set_xlim(0.7, 2.75)
from matplotlib.lines import Line2D
handles = [
    Line2D([0], [0], color="#1f77b4", marker="s", lw=0, label="Univariable"),
    Line2D([0], [0], color="#ff7f0e", marker="s", lw=0,
           label="Adjusted (age + sex + TNM)"),
]
ax.legend(handles=handles, loc="lower right", fontsize=9)
fig.tight_layout()
out = os.path.join(FIG, "gse14520_validation_forest.png")
fig.savefig(out, dpi=200)
print("saved", out)
