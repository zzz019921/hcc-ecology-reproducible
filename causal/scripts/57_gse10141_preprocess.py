# -*- coding: utf-8 -*-
"""GSE10141 preprocessing: DAP1 probe -> symbol (GPL5474), tumor only, log2."""
import gzip
import os
import re

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
MATRIX = os.path.join(CAUSAL, "data", "meta_probe",
                      "GSE10141_series_matrix.txt.gz")
PLATFORM = os.path.join(CAUSAL, "data", "platform",
                        "GPL5474_platform.soft.txt")
OUT = os.path.join(CAUSAL, "data", "gse10141", "processed")
os.makedirs(OUT, exist_ok=True)


def clean(x):
    return x.strip().strip('"').strip()


def parse_platform(path):
    probe2sym = {}
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    last_header = max(i for i, ln in enumerate(lines) if ln.startswith("#"))
    header = [ln for ln in lines if ln.startswith("#")]
    col = {}
    for h in header:
        name = h[1:].split("=")[0].strip()
        col[name] = header.index(h)
    for ln in lines[last_header + 1:]:
        f = ln.split("\t")
        if len(f) <= col["Symbol"]:
            continue
        probe = clean(f[col["ID"]])
        sym = clean(f[col["Symbol"]])
        if sym and re.fullmatch(r"[A-Za-z][A-Za-z0-9_.\-]*", sym):
            probe2sym[probe] = sym
    return probe2sym


def parse_series(path):
    samples = []
    char_rows = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("!Sample_geo_accession"):
                samples = [clean(x) for x in line.split("\t")[1:]]
            elif line.startswith("!Sample_characteristics_ch1"):
                vals = [clean(x) for x in line.split("\t")[1:]]
                key = vals[0].split(":")[0].strip()
                char_rows[key] = [v.split(":", 1)[1].strip() if ":" in v else v
                                  for v in vals]
            elif line.startswith("!series_matrix_table_begin"):
                header = [clean(x) for x in fh.readline().rstrip("\n").split("\t")]
                rows = []
                for dl in fh:
                    if dl.startswith("!series_matrix_table_end"):
                        break
                    rows.append([clean(x) for x in dl.rstrip("\n").split("\t")])
                break
    expr = pd.DataFrame(rows, columns=header).rename(
        columns={header[0]: "probe"}).set_index("probe").astype(float)
    meta = pd.DataFrame(char_rows)
    meta.index = samples
    return expr, meta


probe2sym = parse_platform(PLATFORM)
expr, meta = parse_series(MATRIX)
print("platform probes with symbol:", len(probe2sym))
print("matrix:", expr.shape, "| metadata:", meta.shape)
print("signal range:", float(expr.values.min()), float(expr.values.max()))

# all 80 are tumor; log2 (floor non-positive)
floor_v = float(expr.values[expr.values > 0].min()) / 2.0
log_t = np.log2(expr.clip(lower=floor_v))

# map probes to symbol (one symbol per probe here); average duplicate symbols
gene_acc = {}
for probe, sym in probe2sym.items():
    if probe in log_t.index:
        gene_acc.setdefault(sym, []).append(log_t.loc[probe])
gene_df = pd.DataFrame(
    {g: pd.concat(rows, axis=1).mean(axis=1) for g, rows in gene_acc.items()}).T
gene_df.columns = expr.columns
print("gene-level matrix:", gene_df.shape)

# clinical
status_key = [k for k in meta.columns if k.startswith("survival status")][0]
time_key = [k for k in meta.columns if k.startswith("survival time")][0]
# The status field reads 'alive or censored, 1: dead) : <0/1>'; take trailing digit
os_status = pd.to_numeric(
    meta[status_key].astype(str).str.extract(r"(\d+)\s*$")[0],
    errors="coerce")
clin = pd.DataFrame({
    "GSM": expr.columns,
    "OS_status": os_status.values,
    "OS_days": pd.to_numeric(meta[time_key], errors="coerce").values,
    "MVI": meta["microvascular invasion"].values,
    "Satellite": meta["satellite lesions"].values,
    "HCV": meta["hepatitis c virus"].values,
    "HBV": meta["hepatitis b virus (hbs antigen)"].values,
})
gene_df.to_csv(os.path.join(OUT, "gse10141_gene_tumor.tsv"), sep="\t")
clin.to_csv(os.path.join(OUT, "gse10141_clinical_tumor.tsv"), sep="\t",
            index=False)
print("OS events:", int(clin.OS_status.sum()), "/",
      int(clin.OS_status.notna().sum()))

SETS = {
    "LIPID_CORE": ["APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"],
    "CD8_CYTOTOXIC": ["CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"],
    "LCN2_BARRIER": ["LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                     "TGFB1", "LOX", "MMP2"],
}
for name, genes in SETS.items():
    present = [g for g in genes if g in gene_df.index]
    missing = [g for g in genes if g not in gene_df.index]
    print(f" {name}: {len(present)}/{len(genes)} present; missing={missing}")
