# -*- coding: utf-8 -*-
"""Patient-level (n=4, regions nested) summary; descriptive effect sizes only."""
import os, glob
import numpy as np, pandas as pd
from scipy.stats import spearmanr

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,"results","GSE281759")
PROG=["LIPID_EXCLUSION","FABP5_TAM","LCN2_BARRIER","SLC7A11_MYELOID","GPX4_REDOX","CD8_T"]
GENES=["FABP5","LCN2","SLC7A11","SPP1"]

frames=[pd.read_csv(f) for f in glob.glob(os.path.join(OUT,"*_spot_scores.csv"))]
df=pd.concat(frames,ignore_index=True)
print("pooled spots:",len(df),"regions:",df.region.nunique())

# 1) patient-level means
pat=df.groupby(["patient","recurrence"])[PROG].mean().reset_index()
pat.to_csv(os.path.join(OUT,"patient_summary.csv"),index=False)
print("\npatient means:\n",pat.round(3).to_string(index=False))

# 2) region-level Moran average per patient
reg=pd.read_csv(os.path.join(OUT,"region_summary.csv"))
moran_cols=[p+"_moranI" for p in PROG]
pm=reg.groupby("patient")[moran_cols].mean().reset_index()
pm.to_csv(os.path.join(OUT,"patient_moran.csv"),index=False)

# 3) recurrent (B013,C008) vs non-recurrent (A009); descriptive, no p-value (n=3 vs 1)
rec_pat=pat[pat.patient.isin(["B013","C008"])]
non_pat=pat[pat.patient=="A009"]
rows=[]
for p in PROG:
    rows.append({"program":p,
        "recurrent_mean":rec_pat[p].mean(),"nonrecurrent_mean":non_pat[p].mean(),
        "difference":rec_pat[p].mean()-non_pat[p].mean()})
pd.DataFrame(rows).to_csv(os.path.join(OUT,"recurrent_vs_nonrecurrent.csv"),index=False)

# 4) C004 paired recurrent vs primary (within-patient difference)
c=df[df.patient=="C004"]
cp=c[c.tissue=="primary"][PROG].mean(); cr=c[c.tissue=="recurrent"][PROG].mean()
pair=pd.DataFrame({"program":PROG,"primary":cp.values,"recurrent":cr.values,
                   "paired_diff":(cr-cp).values})
pair.to_csv(os.path.join(OUT,"c004_pairwise.csv"),index=False)
print("\nC004 paired:\n",pair.round(3).to_string(index=False))

# 5) pooled Spearman: programs vs key genes (demonstrates gene != program)
allvars=PROG+[g+"_expr" for g in GENES]
corr=pd.DataFrame(index=allvars,columns=allvars,dtype=float)
for a in allvars:
    for b in allvars:
        corr.loc[a,b]=spearmanr(df[a],df[b]).statistic
corr.to_csv(os.path.join(OUT,"program_gene_correlation.csv"))
print("\nkey gene vs own-named program Spearman:")
for g in GENES:
    pname={"FABP5":"FABP5_TAM","LCN2":"LCN2_BARRIER","SLC7A11":"SLC7A11_MYELOID"}.get(g)
    if pname: print(f"  {g} expr vs {pname}: r={corr.loc[g+'_expr',pname]:.3f}")

# 6) within-region program co-occurrence (mean of regional Spearman)
regs_corr=[]
for r,sub in df.groupby("region"):
    m=sub[PROG].corr(method="spearman"); regs_corr.append(m)
co=sum(regs_corr)/len(regs_corr)
co.to_csv(os.path.join(OUT,"program_colocalization_regional.csv"))
print("\nregional co-localization (FABP5_TAM vs LCN2_BARRIER):",
      round(co.loc["FABP5_TAM","LCN2_BARRIER"],3))
print("PATIENT SUMMARY COMPLETE")
