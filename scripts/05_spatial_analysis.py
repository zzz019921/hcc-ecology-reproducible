#!/usr/bin/env python3
"""Per-spot program scoring and spatial inference for the Visium samples.

Fixed gene definitions are used; no genes are reselected on outcomes. The patient
is the inferential unit (regions nested within patients).
"""
import os
import numpy as np
import scanpy as sc
import pandas as pd
from esda.moran import Moran
from libpysal.weights import KNN

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROGRAMS = {
    "LIPID_EXCLUSION": ["APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"],
    "FABP5_TAM": ["FABP5", "SPP1", "TREM2", "APOE", "C1QA", "C1QB", "C1QC", "FOLR2", "CD163", "MRC1"],
    "LCN2_BARRIER": ["LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1", "TGFB1", "LOX", "MMP2"],
    "SLC7A11_MYELOID": ["SLC7A11", "MPO", "ELANE", "S100A8", "S100A9", "S100A12", "FCGR3B", "CSF3R", "CXCR2"],
    "GPX4_REDOX": ["GPX4", "GCLC", "GCLM", "GSS", "NQO1", "TXNRD1", "HMOX1"],
}

def rank_score(adata, genes):
    avail = [g for g in genes if g in adata.var_names]
    ranks = np.apply_along_axis(lambda v: pd.Series(v).rank().values, 0,
                                adata[:, avail].X.toarray())
    return ranks.mean(axis=1)

summary = []
for region in sorted(os.listdir(os.path.join(REPO, "data", "GSE281759"))):
    h5 = os.path.join(REPO, "data", "GSE281759", region)
    if not os.path.isdir(h5):
        continue
    adata = sc.read_visium(h5)
    adata.var_names_make_unique()
    sc.pp.normalize_total(adata, target_sum=1e4)
    sc.pp.log1p(adata)
    for name, genes in PROGRAMS.items():
        adata.obs[name] = rank_score(adata, genes)
    # spatial smoothing across six nearest neighbours
    w = KNN.from_array(adata.obsp["spatial_connectivities"].toarray() if
                       "spatial_connectivities" in adata.obsp else None, k=6)
    # bivariate Moran's I for each program against spatial weights
    for name in PROGRAMS:
        m = Moran(adata.obs[name].values, w, permutations=499)
        summary.append([region, name, m.I, m.p_sim])
    adata.write(os.path.join(REPO, "results", f"{region}_scored.h5ad"))

pd.DataFrame(summary, columns=["region", "program", "moran_I", "p_perm"]).to_csv(
    os.path.join(REPO, "results", "spatial_moran.csv"), index=False)
