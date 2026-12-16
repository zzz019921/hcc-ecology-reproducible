# -*- coding: utf-8 -*-
"""Diagnose non-positive signals in GSE76427 tumor matrix before log2."""
import gzip
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
P = os.path.join(CAUSAL, "data", "meta_probe", "GSE76427_series_matrix.txt.gz")

# reuse the tumor-only raw matrix build quickly
import re


def clean(x):
    return x.strip().strip('"').strip()


samples = []
char_rows = {}
with gzip.open(P, "rt", encoding="utf-8", errors="replace") as fh:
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
tumor_gsm = [g for g in meta.index if "primary hepatocellular carcinoma tumor"
             in meta["tissue"][g].lower()]
mat = expr[tumor_gsm]
vals = mat.values
n_cells = vals.size
n_neg = int((vals < 0).sum())
n_zero = int((vals == 0).sum())
print(f"total cells: {n_cells} | negative: {n_neg} ({100*n_neg/n_cells:.3f}%) | "
      f"zero: {n_zero} ({100*n_zero/n_cells:.3f}%)")
print("global min positive:", float(vals[vals > 0].min()))
print("quantiles of values:", np.nanquantile(vals, [0, .01, .5, .99, 1]))

# probes carrying any negative value
neg_probes = mat.index[(mat < 0).any(axis=1)].tolist()
print("probes with >=1 negative:", len(neg_probes))

TARGET = set("""APOC1 SCD CD36 PLIN2 DGAT2 CYP2E1 AKR1B10 CD8A CD8B PRF1 GZMA GZMB
CCL5 LCN2 SPP1 POSTN FAP COL1A1 COL3A1 TGFB1 LOX MMP2 FABP5 TREM2 APOE C1QA
C1QB C1QC FOLR2 CD163 MRC1""".split())
# map probes to symbols via platform annotation
PLAT = os.path.join(CAUSAL, "data", "platform", "GPL10558.annot.gz")
probe2sym = {}
with gzip.open(PLAT, "rt", encoding="utf-8", errors="replace") as fh:
    hdr = None
    for line in fh:
        if line.startswith("ID\t"):
            hdr = line.rstrip("\n").split("\t")
            break
    ii, si = hdr.index("ID"), hdr.index("Gene symbol")
    for line in fh:
        f = line.rstrip("\n").split("\t")
        if len(f) > si:
            syms = {s.strip() for part in re.split(r"\s?//\s?|///", f[si])
                    for s in [part.strip()] if s in TARGET}
            if syms:
                probe2sym[f[ii].strip()] = syms
hit = {}
for pr in neg_probes:
    if pr in probe2sym:
        hit[pr] = probe2sym[pr]
print("target-gene probes that carry negative values:", hit)
