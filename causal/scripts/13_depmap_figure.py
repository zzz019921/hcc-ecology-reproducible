# -*- coding: utf-8 -*-
"""Figure for DepMap liver/HCC cell-line CRISPR dependency (real data)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
FIG = os.path.join(RES, "figures")
os.makedirs(FIG, exist_ok=True)

detail = pd.read_csv(os.path.join(RES, "depmap_liver_detail.tsv"), sep="\t")
summary = pd.read_csv(os.path.join(RES, "depmap_liver_summary.tsv"), sep="\t")
genes = ["LCN2", "SLC7A11", "GPX4"]
colors = {"LCN2": "#7a5195", "SLC7A11": "#3b6fb6", "GPX4": "#c1573b"}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={"width_ratios": [1.4, 1]})

rng = np.random.default_rng(1)
for i, g in enumerate(genes):
    vals = detail.loc[detail["gene"] == g, "geneEffect"].to_numpy()
    x = rng.normal(i, 0.08, size=len(vals))
    ax1.scatter(x, vals, color=colors[g], alpha=0.75, s=34, zorder=3)
    ax1.scatter(i, vals.mean(), color="black", marker="D", s=42, zorder=4)
ax1.axhline(-0.5, color="grey", ls="--", lw=1)
ax1.text(2.35, -0.52, "dependency cutoff -0.5", ha="right", fontsize=8)
ax1.set_xticks(range(len(genes))); ax1.set_xticklabels(genes)
ax1.set_ylabel("CRISPR gene effect (Chronos)")
ax1.set_title("Gene effect across 25 HCC cell lines")

fr = {r["gene"]: r["frac_dependent"] for _, r in summary.iterrows()}
ax2.bar(range(len(genes)), [fr[g] if fr[g] != "NA" else 0 for g in genes],
        color=[colors[g] for g in genes], width=0.6)
for i, g in enumerate(genes):
    v = fr[g]
    ax2.text(i, (v if v != "NA" else 0) + 0.02, f"{v}", ha="center", fontsize=9)
ax2.set_xticks(range(len(genes))); ax2.set_xticklabels(genes)
ax2.set_ylabel("Fraction of lines with gene effect < -0.5")
ax2.set_ylim(0, 1); ax2.set_title("Strong dependency fraction")

fig.tight_layout()
out = os.path.join(FIG, "causal_depmap.png")
fig.savefig(out, dpi=300)
print("saved", out)
