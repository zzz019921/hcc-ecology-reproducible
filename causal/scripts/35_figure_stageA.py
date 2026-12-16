# -*- coding: utf-8 -*-
"""Figure 11: Stage A four-panel computational strengthening (real outputs)."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
REPO = os.path.dirname(CAUSAL)
OUT = os.path.join(CAUSAL, "results", "figure_stageA")
os.makedirs(OUT, exist_ok=True)

fig, axes = plt.subplots(2, 2, figsize=(15, 11))

# ---------- Panel A: GSE14520 independent TTE forest ----------
ax = axes[0, 0]
cox = pd.read_csv(os.path.join(CAUSAL, "results", "gse14520",
                               "gse14520_cox_validation.tsv"), sep="\t")
labels, colors = [], []
for i, (_, r) in enumerate(cox.iterrows()):
    labels.append(f"{r.endpoint} {r.component.replace('_EXCLUSION','').replace('_BARRIER','')} ({r.model})")
    colors.append("#1f6fb2" if r.model == "univariable" else "#e08214")
y = np.arange(len(cox))[::-1]
for yi, (_, r) in zip(y, cox.iterrows()):
    c = "#1f6fb2" if r.model == "univariable" else "#e08214"
    ax.errorbar(r.HR, yi, xerr=[[r.HR - r.lower95], [r.upper95 - r.HR]],
                fmt="o", color=c, ecolor=c, capsize=3, ms=7)
ax.axvline(1, color="gray", ls="--", lw=1)
ax.set_yticks(y)
ax.set_yticklabels(labels, fontsize=8)
ax.set_xlabel("Hazard ratio (per 1-SD program score)")
ax.set_title("A. GSE14520 independent time-to-event validation", fontsize=11,
             loc="left")
ax.legend(handles=[Patch(color="#1f6fb2", label="Univariable (n=221)"),
                   Patch(color="#e08214", label="Adjusted age/sex/TNM (n=173)")],
          fontsize=8, loc="lower right")

# ---------- Panel B: RCTD pooled Spearman ----------
ax = axes[0, 1]
corr = pd.read_csv(os.path.join(REPO, "results", "GSE281759", "rctd_analysis",
                                "correlation_overall.tsv"), sep="\t")
blabels = [f"{r.program.replace('_EXCLUSION','').replace('_BARRIER','')} vs {r.celltype}"
           for _, r in corr.iterrows()]
yb = np.arange(len(corr))[::-1]
cols = ["#2c7fb8" if v > 0 else "#d7301f" for v in corr.spearman_rho]
ax.barh(yb, corr.spearman_rho, color=cols)
for yi, v in zip(yb, corr.spearman_rho):
    ax.text(v + (0.02 if v > 0 else -0.02), yi, f"{v:.2f}",
            va="center", ha="left" if v > 0 else "right", fontsize=8)
ax.axvline(0, color="gray", lw=1)
ax.set_yticks(yb)
ax.set_yticklabels(blabels, fontsize=8)
ax.set_xlim(-0.35, 0.8)
ax.set_xlabel("Pooled Spearman rho (27,193 spots, 4 patients)")
ax.set_title("B. RCTD deconvolution: program vs cell-type weight", fontsize=11,
             loc="left")

# ---------- Panel C: GSE149614 program x celltype heatmap ----------
ax = axes[1, 0]
pb = pd.read_csv(os.path.join(CAUSAL, "results", "gse149614",
                              "program_by_celltype.tsv"), sep="\t")
mat = pb.pivot(index="program", columns="celltype", values="mean_score")
mat = mat[["B", "Endothelial", "Fibroblast", "Hepatocyte", "Myeloid", "T/NK"]]
im = ax.imshow(mat.values, aspect="auto", cmap="YlOrRd")
ax.set_xticks(range(mat.shape[1]))
ax.set_xticklabels(mat.columns, rotation=45, ha="right", fontsize=8)
ax.set_yticks(range(mat.shape[0]))
ax.set_yticklabels([x.replace("_", " ") for x in mat.index], fontsize=8)
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        ax.text(j, i, f"{mat.values[i, j]:.2f}", ha="center", va="center",
                fontsize=7, color="black")
fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="mean logCP10K score")
ax.set_title("C. GSE149614 independent scRNA (10 patients, 71,915 cells)",
             fontsize=11, loc="left")

# ---------- Panel D: GSE238264 FABP5 patient-level ----------
ax = axes[1, 1]
ss = pd.read_csv(os.path.join(CAUSAL, "results", "gse238264", "spot_scores.tsv"),
                 sep="\t")
pm = ss.groupby(["patient", "response"])["FABP5_TAM"].mean().reset_index()
for resp, c, off in [("R", "#2c7fb8", -0.12), ("NR", "#d7301f", 0.12)]:
    sub = pm[pm.response == resp].reset_index(drop=True)
    xs = np.zeros(len(sub)) + off
    ax.scatter(xs, sub.FABP5_TAM, color=c, s=90, zorder=3,
               label=f"{resp} (n={len(sub)})")
    order = np.argsort(sub.FABP5_TAM.values)
    dy_dir = 1 if resp == "R" else -1
    for rank, k in enumerate(order):
        v = sub.FABP5_TAM[k]
        stagger = (rank - (len(sub) - 1) / 2) * 0.045
        ax.annotate(sub.patient[k], xy=(off, v),
                    xytext=(off + 0.05, v + dy_dir * 0.05 + stagger),
                    fontsize=8, va="center",
                    arrowprops=dict(arrowstyle="-", lw=0.6, color="gray"))
ax.boxplot([pm[pm.response == "R"].FABP5_TAM,
            pm[pm.response == "NR"].FABP5_TAM],
           positions=[-0.12, 0.12], widths=0.12, showfliers=False,
           medianprops=dict(color="black"))
ax.axhline(0, color="gray", lw=0.8)
ax.set_xticks([-0.12, 0.12])
ax.set_xticklabels(["Responder", "Non-responder"])
ax.set_xlim(-0.5, 0.5)
ax.set_ylabel("Patient-mean FABP5_TAM score")
ax.set_title("D. GSE238264 neoadjuvant cabozantinib+nivolumab (exact MW p=0.057)",
             fontsize=11, loc="left")
ax.legend(fontsize=8, loc="upper right")

plt.tight_layout()
out_png = os.path.join(OUT, "Figure11_stageA_panels.png")
plt.savefig(out_png, dpi=300, bbox_inches="tight")
print("saved", out_png)
