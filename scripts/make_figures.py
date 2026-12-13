# -*- coding: utf-8 -*-
import os, glob
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,"results","GSE281759"); FIG=os.path.join(OUT,"figures")
os.makedirs(FIG,exist_ok=True)
PROG=["LIPID_EXCLUSION","FABP5_TAM","LCN2_BARRIER","SLC7A11_MYELOID","GPX4_REDOX","CD8_T"]
CMAP="magma"

def spatial_ax(ax,sub,col,title):
    sc=ax.scatter(sub["x"],-sub["y"],c=sub[col],s=14,cmap=CMAP,
                  norm=Normalize(vmin=sub[col].quantile(.01),vmax=sub[col].quantile(.99)))
    ax.set_title(title,fontsize=9); ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
    return sc

# 1) per-sample spatial maps (6 panels)
files=sorted(glob.glob(os.path.join(OUT,"*_spot_scores.csv")))
for f in files:
    sub=pd.read_csv(f); region=sub.region.iloc[0]
    fig,axes=plt.subplots(2,3,figsize=(11,7.2)); fig.suptitle(region,fontsize=12)
    for ax,p in zip(axes.ravel(),PROG):
        spatial_ax(ax,sub,p,p)
    fig.tight_layout(rect=[0,0,1,.97]); fig.savefig(os.path.join(FIG,f"{region}_programs.png"),dpi=150)
    plt.close(fig)
print("spatial maps done:",len(files))

# 2) region x program heatmap (column z-scores)
reg=pd.read_csv(os.path.join(OUT,"region_summary.csv"))
mean_cols=[p+"_mean" for p in PROG]
M=reg[mean_cols].copy(); M.columns=PROG
Z=(M-M.mean())/M.std()
fig,ax=plt.subplots(figsize=(9,7)); im=ax.imshow(Z.values,aspect="auto",cmap="RdBu_r",vmin=-2,vmax=2)
ax.set_xticks(range(6)); ax.set_xticklabels(PROG,rotation=45,ha="right")
labels=[f"{r} ({p},{'R' if rec==1 else 'NR'})" for r,p,rec in zip(reg.region,reg.patient,reg.recurrence)]
ax.set_yticks(range(len(reg))); ax.set_yticklabels(labels,fontsize=8)
fig.colorbar(im,label="z-score"); ax.set_title("Regional program scores")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"region_program_heatmap.png"),dpi=180); plt.close(fig)

# 3) Moran's I grouped bar
fig,ax=plt.subplots(figsize=(12,5)); x=np.arange(len(reg)); w=0.13
for i,p in enumerate(PROG):
    ax.bar(x+(i-2.5)*w,reg[p+"_moranI"],w,label=p)
ax.set_xticks(x); ax.set_xticklabels(reg.region,rotation=45,ha="right",fontsize=8)
ax.set_ylabel("Moran's I"); ax.axhline(0,color="k",lw=.6); ax.legend(fontsize=7,ncol=3)
ax.set_title("Global spatial autocorrelation by region")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"moranI_bar.png"),dpi=180); plt.close(fig)

# 4) C004 paired spatial comparison
c004=[f for f in files if os.path.basename(f).startswith("C004")]
if c004:
    subs={pd.read_csv(f).tissue.iloc[0]:pd.read_csv(f) for f in c004}
    fig,axes=plt.subplots(2,6,figsize=(20,7))
    fig.suptitle("C004: primary (T1P) vs recurrent (T1R)",fontsize=12)
    for j,p in enumerate(PROG):
        spatial_ax(axes[0,j],subs["primary"],p,"P:"+p)
        spatial_ax(axes[1,j],subs["recurrent"],p,"R:"+p)
    fig.tight_layout(rect=[0,0,1,.96]); fig.savefig(os.path.join(FIG,"C004_paired.png"),dpi=150); plt.close(fig)
print("C004 paired done")

# 5) gene expression vs program score (demonstrates non-equivalence)
for gene,pname in [("FABP5","FABP5_TAM"),("LCN2","LCN2_BARRIER"),("SLC7A11","SLC7A11_MYELOID")]:
    f=files[0]; sub=pd.read_csv(f); region=sub.region.iloc[0]
    fig,axes=plt.subplots(1,3,figsize=(13,4.2))
    spatial_ax(axes[0],sub,gene+"_expr",gene+" expression")
    spatial_ax(axes[1],sub,pname,pname+" program")
    axes[2].scatter(sub[gene+"_expr"],sub[pname],s=6,alpha=.4)
    r=sub[[gene+"_expr",pname]].corr(method="spearman").iloc[0,1]
    axes[2].set_xlabel(gene+" expr"); axes[2].set_ylabel(pname); axes[2].set_title(f"Spearman r={r:.2f}")
    fig.suptitle(f"{region}: gene vs program ({gene})")
    fig.tight_layout(); fig.savefig(os.path.join(FIG,f"gene_vs_program_{gene}.png"),dpi=150); plt.close(fig)
print("gene vs program done")

# 6) patient means
pat=pd.read_csv(os.path.join(OUT,"patient_summary.csv"))
fig,ax=plt.subplots(figsize=(10,5)); x=np.arange(len(pat)); w=.13
for i,p in enumerate(PROG):
    ax.bar(x+(i-2.5)*w,pat[p],w,label=p)
ax.set_xticks(x); ax.set_xticklabels([f"{p} (R={r})" for p,r in zip(pat.patient,pat.recurrence)])
ax.set_ylabel("mean program score"); ax.legend(fontsize=8,ncol=3); ax.set_title("Patient-level program means")
fig.tight_layout(); fig.savefig(os.path.join(FIG,"patient_means.png"),dpi=180); plt.close(fig)
print("FIGURES COMPLETE")
