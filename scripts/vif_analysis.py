# -*- coding: utf-8 -*-
import os, glob, pandas as pd, numpy as np
from statsmodels.stats.outliers_influence import variance_inflation_factor
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
progs=["LIPID_EXCLUSION","FABP5_TAM","LCN2_BARRIER","SLC7A11_MYELOID","GPX4_REDOX","CD8_T"]
frames=[]
for p in sorted(glob.glob(os.path.join(ROOT,"results","GSE281759","*_spot_scores.csv"))):
    frames.append(pd.read_csv(p)[progs])
X=pd.concat(frames,ignore_index=True)
print("pooled spots:",len(X))
print("\nPearson correlation matrix:")
print(X.corr(method="pearson").round(3).to_string())
print("\nSpearman correlation matrix:")
print(X.corr(method="spearman").round(3).to_string())
print("\nVIF (pooled, all 6 programs):")
Xv=X.values
for i,c in enumerate(progs):
    print(f"  {c:18s} VIF={variance_inflation_factor(Xv,i):.3f}")
# VIF for the five biology programs (exclude CD8 control)
five=[c for c in progs if c!="CD8_T"]; X5=X[five].values
print("\nVIF (5 biology programs, exclude CD8):")
for i,c in enumerate(five):
    print(f"  {c:18s} VIF={variance_inflation_factor(X5,i):.3f}")
# per-region VIF range
rows=[]
for p in sorted(glob.glob(os.path.join(ROOT,"results","GSE281759","*_spot_scores.csv"))):
    d=pd.read_csv(p)[progs].values
    rows.append([os.path.basename(p).split("_spot")[0]]+[variance_inflation_factor(d,i) for i in range(len(progs))])
rv=pd.DataFrame(rows,columns=["region"]+progs)
print("\nPer-region VIF max across programs:", round(float(rv[progs].max(axis=1).max()),3))
print("Per-region VIF mean across all:", round(float(rv[progs].mean().mean()),3))
out=os.path.join(ROOT,"results","GSE281759","vif_results.csv"); rv.to_csv(out,index=False)
print("saved",out)
