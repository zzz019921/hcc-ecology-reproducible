# -*- coding: utf-8 -*-
"""Figures for the causal-evidence analyses, all built from result files."""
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

plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False})

# 1) Forward cis-MR Wald-ratio forest
mr = pd.read_csv(os.path.join(RES, "mr_primary_wald.tsv"), sep="\t")
fig, ax = plt.subplots(figsize=(7, 3.2))
y = np.arange(len(mr))[::-1]
ax.errorbar(mr["or"], y, xerr=[mr["or"] - mr["or_lci95"], mr["or_uci95"] - mr["or"]],
            fmt="s", color="#3b6fb6", ecolor="#3b6fb6", capsize=3, ms=7)
ax.axvline(1, color="grey", ls="--", lw=1)
for yi, (_, r) in zip(y, mr.iterrows()):
    ax.text(1.85, yi, f"OR={r['or']:.2f} ({r['or_lci95']:.2f}-{r['or_uci95']:.2f}), p={r['pval']:.3f}",
            va="center", fontsize=9)
ax.set_yticks(y); ax.set_yticklabels(mr["gene"])
ax.set_xlabel("Odds ratio for HCC (per 1-SD higher expression)")
ax.set_xlim(0.5, 1.8); ax.set_ylim(-0.7, len(mr) - 0.3)
ax.set_title("Forward cis-MR (Wald ratio, lead eQTL SNP)")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "causal_mr_forest.png"), dpi=300); plt.close(fig)

# 2) Colocalisation PP.H4
co = pd.read_csv(os.path.join(RES, "coloc_summary.tsv"), sep="\t")
fig, ax = plt.subplots(figsize=(6.5, 3.2))
x = np.arange(len(co))
ax.bar(x, co["PP.H4"], color="#c1573b", width=0.6)
ax.axhline(0.8, color="grey", ls="--", lw=1)
ax.text(len(co) - 0.5, 0.82, "PP.H4 = 0.8 threshold", ha="right", fontsize=8)
for xi, v in zip(x, co["PP.H4"]):
    ax.text(xi, v + 0.02, f"{v:.3f}", ha="center", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(co["gene"])
ax.set_ylabel("Posterior probability H4 (shared causal variant)")
ax.set_ylim(0, 1); ax.set_title("eQTL–HCC colocalisation")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "causal_coloc.png"), dpi=300); plt.close(fig)

# 3) Mediation effects
me = pd.read_csv(os.path.join(RES, "mediation_effects.tsv"), sep="\t")
fig, ax = plt.subplots(figsize=(6.5, 3.2))
y = np.arange(len(me))[::-1]
ax.errorbar(me["HR"], y,
            xerr=[me["HR"] - me["HR_lower95"], me["HR_upper95"] - me["HR"]],
            fmt="o", color="#3b8a5b", ecolor="#3b8a5b", capsize=3, ms=7)
ax.axvline(1, color="grey", ls="--", lw=1)
for yi, (_, r) in zip(y, me.iterrows()):
    ax.text(1.32, yi, f"{r['HR']:.3f} ({r['HR_lower95']:.3f}-{r['HR_upper95']:.3f})",
            va="center", fontsize=9)
ax.set_yticks(y); ax.set_yticklabels(me["effect"])
ax.set_xlabel("Hazard ratio (per +1 SD LIPID_CORE)")
ax.set_xlim(0.75, 1.3); ax.set_ylim(-0.7, len(me) - 0.3)
ax.set_title("Counterfactual mediation (g-computation)")
fig.tight_layout(); fig.savefig(os.path.join(FIG, "causal_mediation.png"), dpi=300); plt.close(fig)

print("saved to", FIG)
