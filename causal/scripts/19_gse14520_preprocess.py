# -*- coding: utf-8 -*-
"""Parse GSE14520: map probes to genes, keep tumor samples, aggregate to gene level."""
import gzip
import os
import re

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "gse14520")
OUT = os.path.join(ROOT, "data", "gse14520", "processed")
os.makedirs(OUT, exist_ok=True)


def clean(x):
    return x.strip().strip('"').strip()


def parse_annot(path):
    probe2genes = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        in_table = False
        header = None
        for line in f:
            s = line.rstrip("\n")
            if s.strip() == "!platform_table_begin":
                in_table = True
                header = next(f).rstrip("\n").split("\t")
                continue
            if not in_table:
                continue
            if s.strip() == "!platform_table_end":
                break
            fields = s.split("\t")
            if len(fields) < 3:
                continue
            probe = clean(fields[0])
            sym_field = clean(fields[2])
            syms = set()
            for part in sym_field.split("///"):
                sym = part.strip()
                if not sym or sym == "---":
                    continue
                if re.fullmatch(r"[A-Za-z][A-Za-z0-9_.\-]*", sym):
                    syms.add(sym)
            if syms:
                probe2genes[probe] = syms
    return probe2genes


def parse_clinical(path):
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        df = pd.read_csv(f, sep="\t", dtype=str)
    df.columns = [clean(c) for c in df.columns]
    return df


def parse_matrix(path):
    rows = []
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
        in_table = False
        header = None
        for line in f:
            s = line.rstrip("\n")
            if s.startswith("!series_matrix_table_begin"):
                in_table = True
                header = [clean(x) for x in next(f).rstrip("\n").split("\t")]
                continue
            if not in_table:
                continue
            if s.startswith("!series_matrix_table_end"):
                break
            vals = [clean(x) for x in s.split("\t")]
            rows.append(vals)
    df = pd.DataFrame(rows, columns=header)
    df = df.rename(columns={df.columns[0]: "probe"})
    df = df.set_index("probe")
    return df.astype(float)


probe2genes = parse_annot(os.path.join(DATA, "GPL3921.annot.gz"))
clinical = parse_clinical(os.path.join(DATA, "GSE14520_Extra_Supplement.txt.gz"))
mat = parse_matrix(os.path.join(DATA, "GSE14520-GPL3921_series_matrix.txt.gz"))

print("probes with gene symbols:", len(probe2genes))
print("matrix probes:", mat.shape[0], "samples:", mat.shape[1])
print("value range:", float(mat.values.min()), float(mat.values.max()),
      "(log2 scale if ~2-14)")

# Tumor samples with clinical records
tumor = clinical[clinical["Tissue Type"].str.strip() == "Tumor"].copy()
tumor = tumor.dropna(subset=["Affy_GSM"])
tumor_gsm = [g.strip() for g in tumor["Affy_GSM"] if g.strip() in mat.columns]
print("tumor clinical rows:", len(tumor), "with matrix:", len(tumor_gsm))

# Restrict expression to tumor samples present in both
mat_t = mat[tumor_gsm]

# Aggregate probes to genes (mean on the log2 scale); split multi-symbol probes
gene_acc = {}
for probe, genes in probe2genes.items():
    if probe not in mat_t.index:
        continue
    row = mat_t.loc[probe]
    for g in genes:
        gene_acc.setdefault(g, []).append(row)
gene_df = pd.DataFrame(
    {g: pd.concat(rows, axis=1).mean(axis=1) for g, rows in gene_acc.items()}
).T
gene_df.columns = mat_t.columns
print("gene-level matrix:", gene_df.shape)

# Clinical table aligned to tumor GSM
clin = tumor.copy()
clin["Affy_GSM"] = clin["Affy_GSM"].str.strip()
clin = clin.set_index("Affy_GSM").loc[gene_df.columns]
keep = pd.DataFrame({
    "GSM": gene_df.columns,
    "OS_status": pd.to_numeric(clin["Survival status"], errors="coerce").values,
    "OS_months": pd.to_numeric(clin["Survival months"], errors="coerce").values,
    "RFS_status": pd.to_numeric(clin["Recurr status"], errors="coerce").values,
    "RFS_months": pd.to_numeric(clin["Recurr months"], errors="coerce").values,
    "Age": pd.to_numeric(clin["Age"], errors="coerce").values,
    "Gender": clin["Gender"].str.strip().values,
    "TNM": clin["TNM staging"].str.strip().values,
    "BCLC": clin["BCLC staging"].str.strip().values,
})

gene_df.to_csv(os.path.join(OUT, "gse14520_gene_tumor.tsv"), sep="\t")
keep.to_csv(os.path.join(OUT, "gse14520_clinical_tumor.tsv"), sep="\t",
            index=False)

print("\nOS events:", int(keep.OS_status.sum()), "/", keep.OS_status.notna().sum())
print("RFS events:", int(keep.RFS_status.sum()), "/", keep.RFS_status.notna().sum())
print("RFS month range:", keep.RFS_months.min(), keep.RFS_months.max())

# Program gene coverage check
SETS = {
    "LIPID_CORE": ["APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"],
    "CD8_CYTOTOXIC": ["CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"],
    "LCN2_BARRIER": ["LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                     "TGFB1", "LOX", "MMP2"],
}
print("\nprogram gene coverage:")
for name, genes in SETS.items():
    present = [g for g in genes if g in gene_df.index]
    missing = [g for g in genes if g not in gene_df.index]
    print(f"  {name}: {len(present)}/{len(genes)} present; missing={missing}")
