# -*- coding: utf-8 -*-
"""Shared utilities for the GSE281759 spatial unit-of-analysis sensitivity tests.

The log-normalisation, target gene set, multi-gene program definitions and the
k-NN/Moran machinery are kept identical to scripts/spatial_analysis.py so that
every sensitivity result is directly comparable to the published primary analysis.
All numbers are computed from data; nothing is estimated or hard-coded.
"""
import os
import warnings

import numpy as np
import pandas as pd
import scipy.io as sio
from libpysal.weights import KNN, DistanceBand
from esda.moran import Moran, Moran_Local

warnings.filterwarnings("ignore")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "data", "GSE281759")
OUT = os.path.join(ROOT, "results", "GSE281759")
SENS_OUT = os.path.join(OUT, "sensitivity")
os.makedirs(SENS_OUT, exist_ok=True)

PROGRAMS = {
    "LIPID_EXCLUSION": ["APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"],
    "FABP5_TAM": ["FABP5", "SPP1", "TREM2", "APOE", "C1QA", "C1QB", "C1QC",
                  "FOLR2", "CD163", "MRC1"],
    "LCN2_BARRIER": ["LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                     "TGFB1", "LOX", "MMP2"],
    "SLC7A11_MYELOID": ["SLC7A11", "MPO", "ELANE", "S100A8", "S100A9",
                        "S100A12", "FCGR3B", "CSF3R", "CXCR2"],
    "GPX4_REDOX": ["GPX4", "GCLC", "GCLM", "GSS", "NQO1", "TXNRD1", "HMOX1"],
}
CD8 = ["CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"]
KEY_GENES = ["FABP5", "LCN2", "SLC7A11", "SPP1"]
PROGRAM_NAMES = list(PROGRAMS) + ["CD8_T"]
TARGET = sorted(set(g for v in PROGRAMS.values() for g in v) | set(CD8) | set(KEY_GENES))

META = {
    "A009N": ("A009", "non_tumor", 0), "A009T1": ("A009", "tumor", 0),
    "A009T2": ("A009", "tumor", 0), "A009T3": ("A009", "tumor", 0),
    "A009T4": ("A009", "tumor", 0), "A009T5": ("A009", "tumor", 0),
    "B0013T1": ("B013", "tumor", 1), "B0013T2": ("B013", "tumor", 1),
    "B0013T3": ("B013", "tumor", 1), "B0013T4": ("B013", "tumor", 1),
    "B013T5": ("B013", "tumor", 1),
    "C004T1P": ("C004", "primary", 1), "C004T1R": ("C004", "recurrent", 1),
    "C008T1": ("C008", "tumor", 1), "C008T2": ("C008", "tumor", 1),
    "C008T3": ("C008", "tumor", 1), "C008T4": ("C008", "tumor", 1),
}


def read_sample(region):
    """Return (lognorm expression of in-tissue spots, coordinates, barcodes)."""
    feats = pd.read_csv(os.path.join(DATA, f"{region}_features.tsv.gz"),
                        sep="\t", header=None, compression="gzip")
    symbols = feats[1].values
    barcodes = pd.read_csv(os.path.join(DATA, f"{region}_barcodes.tsv.gz"),
                           header=None, compression="gzip")[0].values
    M = sio.mmread(os.path.join(DATA, f"{region}_matrix.mtx.gz")).tocsr()
    pos = pd.read_csv(os.path.join(DATA, f"{region}_tissue_positions_list.csv.gz"),
                      header=None, compression="gzip",
                      names=["barcode", "in_tissue", "row", "col", "y", "x"])
    pos = pos.set_index("barcode").loc[barcodes].reset_index()
    keep = ~pd.Series(symbols).duplicated().values
    M = M[keep]
    symbols = symbols[keep]
    lib = np.asarray(M.sum(0)).ravel()
    X = M.multiply(1.0 / np.where(lib == 0, 1, lib)).tocsr() * 1e4
    X.data = np.log1p(X.data)
    tm = pos["in_tissue"].values == 1
    sym_ix = {g: i for i, g in enumerate(symbols)}
    cols = [g for g in TARGET if g in sym_ix]
    sub = X[[sym_ix[g] for g in cols], :][:, tm].toarray().T
    d = pd.DataFrame(sub, columns=cols)
    d["barcode"] = barcodes[tm]
    d["region"] = region
    d["patient"] = META[region][0]
    d["tissue"] = META[region][1]
    d["recurrence"] = META[region][2]
    d["x"] = pos.loc[tm, "x"].values
    d["y"] = pos.loc[tm, "y"].values
    return d


def build_big(regions=None):
    """Pooled log-normalised expression (raw log values) for in-tissue spots."""
    if regions is None:
        regions = list(META)
    parts = [read_sample(r) for r in regions]
    big = pd.concat(parts, ignore_index=True)
    return big


def add_program_scores(big, rank_scope="global"):
    """Attach multi-gene program columns.

    rank_scope='global' ranks each gene across every spot in `big`;
    rank_scope='within' ranks each gene independently within each region.
    """
    if rank_scope == "global":
        grank = big[TARGET].rank(axis=0, pct=True)
    elif rank_scope == "within":
        grank = big.groupby("region")[TARGET].rank(pct=True)
    else:
        raise ValueError(f"unknown rank_scope {rank_scope}")
    out = big.copy()
    for pname, genes in PROGRAMS.items():
        out[pname] = grank[[g for g in genes if g in grank.columns]].mean(axis=1)
    out["CD8_T"] = grank[[g for g in CD8 if g in grank.columns]].mean(axis=1)
    return out


def knn_weights(coords, k=6):
    w = KNN.from_array(np.asarray(coords), k=k)
    w.transform = "r"
    return w


def distance_band_weights(coords):
    """Geometric hex-grid neighbours: connect spots at the centre-to-centre spacing.

    The threshold is derived from the data (median nearest-neighbour distance,
    inflated by 10%) rather than assumed, so boundary spots keep only their real
    physical neighbours instead of a forced k.
    """
    c = np.asarray(coords)
    w0 = KNN.from_array(c, k=1)
    nn_dist = np.array([w0.cardinalities[i] for i in range(len(c))], dtype=float)
    # neighbour ids -> distances
    d1 = []
    for i in range(len(c)):
        j = w0.neighbors[i][0]
        d1.append(np.sqrt(((c[i] - c[j]) ** 2).sum()))
    thr = np.median(np.array(d1)) * 1.1
    w = DistanceBand(c, threshold=thr, p=2, binary=True)
    w.transform = "r"
    return w, thr


def moran_i(y, coords, k=6, permutations=999):
    w = knn_weights(coords, k=k)
    mi = Moran(np.asarray(y), w, permutations=permutations)
    return mi.I, mi.p_sim


def moran_full(y, coords, k=6, permutations=999, seed=1):
    w = knn_weights(coords, k=k)
    mi = Moran(np.asarray(y), w, permutations=permutations)
    lm = Moran_Local(np.asarray(y), w, permutations=permutations, seed=seed)
    return {"moranI": mi.I, "moran_p": mi.p_sim,
            "hotspot_frac": float(np.mean(lm.q == 1))}


def region_program_table(big, programs=PROGRAM_NAMES, k=6):
    """Per-region mean + Moran for each program under the scores already in `big`."""
    rows = []
    for region, s in big.groupby("region"):
        s = s.reset_index(drop=True)
        coords = s[["x", "y"]].values
        rec = {"region": region, "patient": META[region][0],
               "tissue": META[region][1], "recurrence": META[region][2],
               "n_spots": len(s)}
        for pname in programs:
            y = s[pname].values
            rec[pname + "_mean"] = y.mean()
            st = moran_full(y, coords, k=k)
            rec[pname + "_moranI"] = st["moranI"]
            rec[pname + "_moran_p"] = st["moran_p"]
            rec[pname + "_hotspot_frac"] = st["hotspot_frac"]
        rows.append(rec)
    return pd.DataFrame(rows)
