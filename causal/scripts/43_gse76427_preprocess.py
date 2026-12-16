# -*- coding: utf-8 -*-
"""GSE76427 preprocessing: probe->gene (GPL10558), tumor only, log2, frozen sets."""
import gzip
import os
import re

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
MATRIX = os.path.join(CAUSAL, "data", "meta_probe",
                      "GSE76427_series_matrix.txt.gz")
PLATFORM = os.path.join(CAUSAL, "data", "platform", "GPL10558.annot.gz")
OUT = os.path.join(CAUSAL, "data", "gse76427", "processed")
os.makedirs(OUT, exist_ok=True)


def clean(x):
    return x.strip().strip('"').strip()


def parse_platform(path):
    """Return probe -> set(symbols)."""
    probe2genes = {}
    with gzip.open(path, "rt", encoding="utf-8", errors="replace") as fh:
        header = None
        for line in fh:
            if line.startswith("ID\t"):
                header = line.rstrip("\n").split("\t")
                break
        id_i = header.index("ID")
        sym_i = header.index("Gene symbol")
        for line in fh:
            fields = line.rstrip("\n").split("\t")
            if len(fields) <= sym_i:
                continue
            probe = clean(fields[id_i])
            syms = set()
            for part in re.split(r"\s?//\s?|///", fields[sym_i]):
                sym = part.strip()
                if sym and re.fullmatch(r"[A-Za-z][A-Za-z0-9_.\-]*", sym):
                    syms.add(sym)
            if syms:
                probe2genes[probe] = syms
    return probe2genes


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


probe2genes = parse_platform(PLATFORM)
expr, meta = parse_series(MATRIX)
print("platform probes mapped:", len(probe2genes))
print("matrix:", expr.shape, "| metadata:", meta.shape)
print("raw signal range:", float(expr.values.min()), float(expr.values.max()))

# Tumor samples
tissue = meta["tissue"].str.lower()
tumor_gsm = [g for g in meta.index if "primary hepatocellular carcinoma tumor"
             in tissue[g]]
print("tumor samples:", len(tumor_gsm))
mat_t = expr[tumor_gsm]

# Floor non-positive background-corrected values (0.087% of cells) to half
# the smallest positive signal, then log2 transform (Illumina intensities).
floor_v = float(mat_t.values[mat_t.values > 0].min()) / 2.0
print("floor value:", floor_v)
log_t = np.log2(mat_t.clip(lower=floor_v))

# Aggregate probes to genes (mean on log2 scale); split multi-gene probes
gene_acc = {}
for probe, genes in probe2genes.items():
    if probe not in log_t.index:
        continue
    row = log_t.loc[probe]
    for g in genes:
        gene_acc.setdefault(g, []).append(row)
gene_df = pd.DataFrame(
    {g: pd.concat(rows, axis=1).mean(axis=1) for g, rows in gene_acc.items()}).T
gene_df.columns = [c for c in tumor_gsm]
print("gene-level matrix:", gene_df.shape)

m = meta.loc[tumor_gsm]
clin = pd.DataFrame({
    "GSM": tumor_gsm,
    "OS_status": pd.to_numeric(m["event_os"], errors="coerce").values,
    "OS_years": pd.to_numeric(m["duryears_os"], errors="coerce").values,
    "RFS_status": pd.to_numeric(m["event_rfs"], errors="coerce").values,
    "RFS_years": pd.to_numeric(m["duryears_rfs"], errors="coerce").values,
    "Age": pd.to_numeric(m["age (years)"], errors="coerce").values,
    "Gender_code": pd.to_numeric(m["gender (1=m, 2=f)"], errors="coerce").values,
    "BCLC": m["bclc_staging"].values,
    "TNM": m["tnm_staging_clinical"].values,
})

gene_df.to_csv(os.path.join(OUT, "gse76427_gene_tumor.tsv"), sep="\t")
clin.to_csv(os.path.join(OUT, "gse76427_clinical_tumor.tsv"), sep="\t",
            index=False)

print("\nOS events:", int(clin.OS_status.sum()), "/",
      int(clin.OS_status.notna().sum()))
print("RFS events:", int(clin.RFS_status.sum()), "/",
      int(clin.RFS_status.notna().sum()))

SETS = {
    "LIPID_CORE": ["APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"],
    "CD8_CYTOTOXIC": ["CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"],
    "LCN2_BARRIER": ["LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                     "TGFB1", "LOX", "MMP2"],
    "FABP5_TAM": ["FABP5", "SPP1", "TREM2", "APOE", "C1QA", "C1QB", "C1QC",
                  "FOLR2", "CD163", "MRC1"],
}
print("\nprogram gene coverage:")
for name, genes in SETS.items():
    present = [g for g in genes if g in gene_df.index]
    missing = [g for g in genes if g not in gene_df.index]
    print(f"  {name}: {len(present)}/{len(genes)} present; missing={missing}")
