# -*- coding: utf-8 -*-
import os, gzip, numpy as np, pandas as pd, scanpy as sc
import matplotlib; matplotlib.use("Agg")
from scipy.io import mmread
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=os.path.join(ROOT,"data","GSE232182"); R=os.path.join(ROOT,"results","GSE232182")
samp={"GSM7317506":"Control","GSM7317507":"CD-HFD_LowAFP","GSM7317508":"CD-HFD_HighAFP","GSM7317509":"HCC"}
def read_sample(gsm,name):
    pre=os.path.join(D,gsm+"_15M_"+name+"_")
    with gzip.open(pre+"barcodes.tsv.gz","rt") as f: bar=[x.strip() for x in f]
    with gzip.open(pre+"features.tsv.gz","rt") as f: feats=[x.strip().split("\t") for x in f]
    X=mmread(pre+"matrix.mtx.gz").tocsr().T
    ad=sc.AnnData(X); ad.obs_names=[name+"_"+b for b in bar]
    ad.var_names=[x[1] for x in feats]; ad.var_names_make_unique()
    return ad
adata=sc.concat([read_sample(g,n) for g,n in samp.items()],join="outer",fill_value=0)
ann=pd.read_csv(os.path.join(R,"cell_annotations.csv"),index_col=0)
adata=adata[ann.index].copy(); adata.obs["cell_type"]=ann["cell_type"]
sc.pp.normalize_total(adata,target_sum=1e4); sc.pp.log1p(adata)
rows=[]
for gene in ["Scd1","Scd2"]:
    ix=adata.var_names.get_loc(gene); vals=np.asarray(adata.X[:,ix].todense()).ravel()
    for typ in sorted(adata.obs.cell_type.unique()):
        m=(adata.obs.cell_type==typ).values; v=vals[m]
        rows.append({"gene":gene,"cell_type":typ,"n":int(m.sum()),
                     "pct_expressing":round(100*float((v>0).mean()),2),"mean_logexpr":round(float(v.mean()),3)})
gdf=pd.read_csv(os.path.join(R,"target_gene_distribution.csv"))
gdf=pd.concat([gdf,pd.DataFrame(rows)],ignore_index=True)
gdf.to_csv(os.path.join(R,"target_gene_distribution.csv"),index=False)
print(gdf[gdf.gene.isin(["Scd1","Scd2"])].to_string(index=False))
print("appended; total rows",len(gdf))
