# -*- coding: utf-8 -*-
"""GSE281759 multi-region Visium. GLOBAL pooled rank program scores so regional
means are comparable. Gene expression and multi-gene programs are reported separately."""
import os, warnings
import numpy as np, pandas as pd, scipy.io as sio
from libpysal.weights import KNN
from esda.moran import Moran, Moran_Local
warnings.filterwarnings("ignore")

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA=os.path.join(ROOT,"data","GSE281759"); OUT=os.path.join(ROOT,"results","GSE281759")
os.makedirs(OUT,exist_ok=True)

PROGRAMS={
 "LIPID_EXCLUSION":["APOC1","SCD","CD36","PLIN2","DGAT2","CYP2E1","AKR1B10"],
 "FABP5_TAM":["FABP5","SPP1","TREM2","APOE","C1QA","C1QB","C1QC","FOLR2","CD163","MRC1"],
 "LCN2_BARRIER":["LCN2","SPP1","POSTN","FAP","COL1A1","COL3A1","TGFB1","LOX","MMP2"],
 "SLC7A11_MYELOID":["SLC7A11","MPO","ELANE","S100A8","S100A9","S100A12","FCGR3B","CSF3R","CXCR2"],
 "GPX4_REDOX":["GPX4","GCLC","GCLM","GSS","NQO1","TXNRD1","HMOX1"]}
CD8=["CD8A","CD8B","PRF1","GZMA","GZMB","CCL5"]
KEY_GENES=["FABP5","LCN2","SLC7A11","SPP1"]
TARGET=sorted(set(g for v in PROGRAMS.values() for g in v)|set(CD8)|set(KEY_GENES))

META={
 "A009N":("A009","non_tumor",0),"A009T1":("A009","tumor",0),"A009T2":("A009","tumor",0),
 "A009T3":("A009","tumor",0),"A009T4":("A009","tumor",0),"A009T5":("A009","tumor",0),
 "B0013T1":("B013","tumor",1),"B0013T2":("B013","tumor",1),"B0013T3":("B013","tumor",1),
 "B0013T4":("B013","tumor",1),"B013T5":("B013","tumor",1),
 "C004T1P":("C004","primary",1),"C004T1R":("C004","recurrent",1),
 "C008T1":("C008","tumor",1),"C008T2":("C008","tumor",1),
 "C008T3":("C008","tumor",1),"C008T4":("C008","tumor",1)}

def read_sample(region):
    feats=pd.read_csv(os.path.join(DATA,f"{region}_features.tsv.gz"),sep="\t",header=None,compression="gzip")
    symbols=feats[1].values
    barcodes=pd.read_csv(os.path.join(DATA,f"{region}_barcodes.tsv.gz"),header=None,compression="gzip")[0].values
    M=sio.mmread(os.path.join(DATA,f"{region}_matrix.mtx.gz")).tocsr()
    pos=pd.read_csv(os.path.join(DATA,f"{region}_tissue_positions_list.csv.gz"),header=None,
                    compression="gzip",names=["barcode","in_tissue","row","col","y","x"])
    pos=pos.set_index("barcode").loc[barcodes].reset_index()
    keep=~pd.Series(symbols).duplicated().values
    return M[keep],symbols[keep],barcodes,pos

def lognorm(M):
    lib=np.asarray(M.sum(0)).ravel()
    n=M.multiply(1.0/np.where(lib==0,1,lib)).tocsr()*1e4
    n.data=np.log1p(n.data); return n, lib

# pass 1: gather target-gene log expression for tissue spots
parts=[]; coord_store={}
for region in META:
    M,symbols,barcodes,pos=read_sample(region)
    X,lib=lognorm(M)
    tm=(pos["in_tissue"].values==1)
    sym_ix={g:i for i,g in enumerate(symbols)}
    cols=[g for g in TARGET if g in sym_ix]
    sub=X[[sym_ix[g] for g in cols],:][:,tm].toarray().T  # spots x genes
    d=pd.DataFrame(sub,columns=cols)
    d["barcode"]=barcodes[tm]; d["region"]=region
    d["total_counts"]=lib[tm]; d["n_genes"]=np.asarray((M[:,tm]>0).sum(0)).ravel()
    d["x"]=pos.loc[tm,"x"].values; d["y"]=pos.loc[tm,"y"].values
    parts.append(d)
big=pd.concat(parts,ignore_index=True)
print("pooled tissue spots:",len(big))

# global percentile rank across ALL spots, then multi-gene program means
grank=big[TARGET].rank(axis=0,pct=True)
for pname,genes in PROGRAMS.items():
    big[pname]=grank[[g for g in genes if g in grank.columns]].mean(axis=1)
big["CD8_T"]=grank[[g for g in CD8 if g in grank.columns]].mean(axis=1)
for g in KEY_GENES:
    big[g+"_expr"]=big[g] if g in big.columns else np.nan

# pass 2: per-sample spatial stats + save
rows=[]
for region in META:
    s=big[big.region==region].reset_index(drop=True)
    coords=s[["x","y"]].values
    s["patient"]=META[region][0]; s["tissue"]=META[region][1]; s["recurrence"]=META[region][2]
    keep_cols=["barcode","region","patient","tissue","recurrence","x","y","total_counts","n_genes"]+\
              list(PROGRAMS)+["CD8_T"]+[g+"_expr" for g in KEY_GENES]
    s[keep_cols].to_csv(os.path.join(OUT,f"{region}_spot_scores.csv"),index=False)
    w=KNN.from_array(coords,k=6); w.transform="r"
    rec={"region":region,"patient":META[region][0],"tissue":META[region][1],
         "recurrence":META[region][2],"n_spots":len(s)}
    for pname in list(PROGRAMS)+["CD8_T"]:
        y=s[pname].values; mi=Moran(y,w,permutations=999)
        rec[pname+"_mean"]=y.mean(); rec[pname+"_moranI"]=mi.I; rec[pname+"_moran_p"]=mi.p_sim
        lm=Moran_Local(y,w,permutations=999,seed=1)
        rec[pname+"_hotspot_frac"]=float(np.mean(lm.q==1))
    rows.append(rec); print("done",region,len(s))
pd.DataFrame(rows).to_csv(os.path.join(OUT,"region_summary.csv"),index=False)
print("REGION SUMMARY SAVED")
