# -*- coding: utf-8 -*-
"""
A-3 independent scRNA replication in GSE149614 (10 patients, 71,915 cells).
Stream the count matrix with numpy, retain target program genes, logCP10K
normalize, score programs, and test cell-type enrichment plus per-patient
directional consistency for APOC1/SCD (lipid, expected Hepatocyte) and
FABP5/SLC7A11 (myeloid, expected Myeloid).
"""
import gzip
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, "data", "gse149614")
OUT = os.path.join(ROOT, "results", "gse149614")
os.makedirs(OUT, exist_ok=True)
COUNT = os.path.join(D, "GSE149614_HCC.scRNAseq.S71915.count.txt.gz")
META = os.path.join(D, "GSE149614_HCC.metadata.updated.txt.gz")

PROGRAMS = {
    "LIPID_CORE": ["APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1",
                   "AKR1B10"],
    "FABP5_TAM": ["FABP5", "SPP1", "TREM2", "APOE", "C1QA", "C1QB", "C1QC",
                  "FOLR2", "CD163", "MRC1"],
    "SLC7A11_MYELOID": ["SLC7A11", "MPO", "ELANE", "S100A8", "S100A9",
                        "S100A12", "FCGR3B", "CSF3R", "CXCR2"],
}
TARGET = {g for genes in PROGRAMS.values() for g in genes}

# ---- metadata ----
meta = {}
with gzip.open(META, "rt", encoding="utf-8") as f:
    header = f.readline().rstrip("\n").split("\t")
    ix = {n: i for i, n in enumerate(header)}
    for line in f:
        p = line.rstrip("\n").split("\t")
        meta[p[ix["Cell"]]] = (p[ix["celltype"]], p[ix["patient"]],
                               p[ix["site"]])

# ---- stream counts with numpy ----
with gzip.open(COUNT, "rt", encoding="utf-8") as f:
    cells = f.readline().rstrip("\n").split("\t")
    n = len(cells)
    total = np.zeros(n, dtype=np.int64)
    kept = {}
    n_rows = 0
    for line in f:
        line = line.rstrip("\n")
        tab = line.find("\t")
        gene = line[:tab]
        arr = np.fromstring(line[tab + 1:], sep="\t", dtype=np.int64)
        total += arr
        if gene in TARGET:
            kept[gene] = arr
        n_rows += 1

missing = sorted(g for g in TARGET if g not in kept)
print("gene rows:", n_rows, "| cells:", n,
      "| target genes found:", len(kept), "/", len(TARGET))
print("missing genes:", missing)

# ---- logCP10K and program scores ----
safe_total = np.where(total > 0, total, 1).astype(np.float64)
lognorm = {g: np.log1p(v / safe_total * 10000.0) for g, v in kept.items()}

program_genes = {name: [g for g in genes if g in lognorm]
                 for name, genes in PROGRAMS.items()}
scores = {}
for name, genes in program_genes.items():
    if genes:
        scores[name] = np.mean([lognorm[g] for g in genes], axis=0)

ctypes = np.array([meta[c][0] for c in cells])
patients = np.array([meta[c][1] for c in cells])
sites = np.array([meta[c][2] for c in cells])
type_order = sorted(set(ctypes))

# ---- global enrichment by cell type ----
with open(os.path.join(OUT, "program_by_celltype.tsv"), "w",
          encoding="utf-8") as fh:
    fh.write("program\tcelltype\tmean_score\tn_cells\n")
    for name, sc in scores.items():
        for ct in type_order:
            m = ctypes == ct
            fh.write(f"{name}\t{ct}\t{sc[m].mean():.6f}\t{int(m.sum())}\n")

with open(os.path.join(OUT, "anchor_by_celltype.tsv"), "w",
          encoding="utf-8") as fh:
    fh.write("gene\tprogram\tcelltype\tmean_logCP10K\n")
    for name, genes in program_genes.items():
        for g in genes:
            for ct in type_order:
                m = ctypes == ct
                fh.write(f"{g}\t{name}\t{ct}\t{lognorm[g][m].mean():.6f}\n")

# ---- per-patient directional consistency (Tumor site only) ----
EXPECT = {"LIPID_CORE": "Hepatocyte", "FABP5_TAM": "Myeloid",
          "SLC7A11_MYELOID": "Myeloid"}
summary_lines = []
with open(os.path.join(OUT, "patient_direction.tsv"), "w",
          encoding="utf-8") as fh:
    fh.write("program\tpatient\texpected_type\texpected_mean\ttop_type\t"
             "top_mean\tconsistent\n")
    for name, sc in scores.items():
        tgt = EXPECT[name]
        consistent = 0
        n_pt = 0
        for pt in sorted(set(patients)):
            m = (patients == pt) & (sites == "Tumor")
            if not m.any():
                continue
            present = set(ctypes[m])
            if tgt not in present:
                continue
            n_pt += 1
            means = {ct: sc[m & (ctypes == ct)].mean() for ct in present}
            top = max(means, key=means.get)
            ok = top == tgt
            consistent += int(ok)
            fh.write(f"{name}\t{pt}\t{tgt}\t{means[tgt]:.4f}\t{top}\t"
                     f"{means[top]:.4f}\t{int(ok)}\n")
        summary_lines.append(f"{name}: {consistent}/{n_pt} Tumor patients with "
                             f"{tgt} as highest-scoring type")

print("\n".join(summary_lines))
print("A-3 REPLICATION COMPLETE ->", OUT)
