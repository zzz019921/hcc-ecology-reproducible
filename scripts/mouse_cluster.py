# -*- coding: utf-8 -*-
import os, gzip, numpy as np, pandas as pd, scanpy as sc
from scipy.io import mmread
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=os.path.join(ROOT,"data","GSE232182"); R=os.path.join(ROOT,"results","GSE232182"); os.makedirs(R,exist_ok=True)
samp={"GSM7317506":"Control","GSM7317507":"CD-HFD_LowAFP","GSM7317508":"CD-HFD_HighAFP","GSM7317509":"HCC"}

def read_sample(gsm,name):
    pre=os.path.join(D,gsm+"_15M_"+name+"_")
    with gzip.open(pre+"barcodes.tsv.gz","rt") as f: bar=[x.strip() for x in f]
    with gzip.open(pre+"features.tsv.gz","rt") as f: feats=[x.strip().split("\t") for x in f]
    sym=[x[1] for x in feats]
    X=mmread(pre+"matrix.mtx.gz").tocsr().T
    ad=sc.AnnData(X)
    ad.obs_names=[name+"_"+b for b in bar]
    ad.var_names=sym; ad.var_names_make_unique()
    ad.obs["sample"]=name
    return ad

adata=sc.concat([read_sample(g,n) for g,n in samp.items()],join="outer",fill_value=0)
adata.var_names_make_unique()
print("raw merged:",adata.shape)
adata.var["mt"]=adata.var_names.str.startswith("mt-")
sc.pp.calculate_qc_metrics(adata,qc_vars=["mt"],inplace=True)
sc.pp.filter_cells(adata,min_genes=200)
sc.pp.filter_genes(adata,min_cells=3)
adata=adata[(adata.obs.pct_counts_mt<20)].copy()
print("after QC:",adata.shape)
sc.pp.normalize_total(adata,target_sum=1e4); sc.pp.log1p(adata)
sc.pp.highly_variable_genes(adata,flavor="seurat",n_top_genes=2000,batch_key="sample")
adata.raw=adata
sc.pp.scale(adata,max_value=10)
sc.tl.pca(adata)
sc.pp.neighbors(adata,n_neighbors=15,n_pcs=30)
sc.tl.leiden(adata,resolution=0.8,flavor="igraph",n_iterations=2)
sc.tl.umap(adata)
print("clusters:",adata.obs.leiden.nunique())
markers={
 "Hepatocyte":["Alb","Apoa1","Ttr","Serpina1","Apoe"],
 "Macrophage":["Adgre1","C1qa","C1qb","Lyz2","Cd68","Mrc1","Ccl2"],
 "Neutrophil":["S100a8","S100a9","Mpo","Elane","Csf3r","S100a12"],
 "T":["Cd3d","Cd3e","Cd8a","Cd4","Cd2"],
 "B":["Cd79a","Ms4a1","Cd19"],
 "NK":["Nkg7","Klrd1","Ncr1","Klrk1"],
 "Endothelial":["Pecam1","Kdr","Cdh5","Cldn5"],
 "Stellate_Fibroblast":["Col1a1","Col3a1","Dcn","Actg2","Rgs5","Col1a2"],
 "Cholangiocyte":["Krt19","Epcam","Sox9","Krt7"],
 "DC":["Flt3","Itgax","Xcr1","Clec9a"],
 "Plasma":["Jchain","Mzb1","Xbp1"],
 "Erythroid":["Hba-a1","Hbb-bs","Hbb-bt","Alas2"]}
for lin,gs in markers.items():
    g=[x for x in gs if x in adata.raw.var_names]
    sc.tl.score_genes(adata,score_name="lin_"+lin,gene_list=g,use_raw=True)
linc=[c for c in adata.obs.columns if c.startswith("lin_")]
cm=adata.obs.groupby("leiden")[linc].mean(); cm.columns=[c.replace("lin_","") for c in cm.columns]
assign=cm.idxmax(axis=1)
print("\ncluster -> lineage:\n",assign.to_string())
adata.obs["cell_type"]=adata.obs.leiden.map(assign)
ct=adata.obs.cell_type.value_counts()
print("\ncell type counts:\n",ct.to_string())
print("\nTOTAL QC cells:",adata.n_obs)
res=[]
for gene in ["Fabp5","Slc7a11","Scd","Gpx4","Lcn2"]:
    if gene not in adata.raw.var_names:
        print("missing",gene); continue
    ix=adata.raw.var_names.get_loc(gene)
    vals=adata.raw.X[:,ix]
    vals=np.asarray(vals.todense()).ravel() if hasattr(vals,"todense") else np.asarray(vals).ravel()
    for typ in adata.obs.cell_type.unique():
        m=(adata.obs.cell_type==typ).values; v=vals[m]
        res.append({"gene":gene,"cell_type":typ,"n":int(m.sum()),
                    "pct_expressing":round(100*float((v>0).mean()),2),"mean_logexpr":round(float(v.mean()),3)})
gdf=pd.DataFrame(res)
print("\ntarget gene distribution:\n",gdf.to_string(index=False))
ct.to_csv(os.path.join(R,"celltype_counts.csv"))
gdf.to_csv(os.path.join(R,"target_gene_distribution.csv"),index=False)
adata.obs[["sample","leiden","cell_type"]].to_csv(os.path.join(R,"cell_annotations.csv"))
sc.settings.figdir=R
sc.pl.umap(adata,color=["cell_type","sample"],show=False,save="_celltype.png")
print("\nsaved results to",R)
