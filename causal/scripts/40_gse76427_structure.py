# -*- coding: utf-8 -*-
"""Detailed structure of GSE76427 series matrix: samples, metadata, expression."""
import gzip
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
PATH = os.path.join(CAUSAL, "data", "meta_probe", "GSE76427_series_matrix.txt.gz")

samples = []
meta_rows = {}
expr_header = None
n_expr = 0
first_data = None
with gzip.open(PATH, "rt", encoding="utf-8", errors="replace") as fh:
    for line in fh:
        if line.startswith("!Sample_geo_accession"):
            samples = [x.strip('"') for x in line.split("\t")[1:]]
        elif line.startswith("!Sample_characteristics_ch1"):
            vals = [x.strip('"') for x in line.split("\t")[1:]]
            key = vals[0].split(":")[0].strip()
            meta_rows[key] = [v.split(":", 1)[1].strip() if ":" in v else v
                              for v in vals]
        elif line.startswith("!series_matrix_table_begin"):
            expr_header = fh.readline().rstrip("\n").split("\t")
            break
    # read a few expression rows
    for line in fh:
        if line.startswith("!series_matrix_table_end"):
            break
        n_expr += 1
        if first_data is None:
            first_data = line.rstrip("\n").split("\t")

print("n samples:", len(samples))
print("expression columns:", len(expr_header), "| header head:", expr_header[:4])
print("first probe row: probe:", first_data[0], "| n fields:", len(first_data),
      "| values:", first_data[1:5])
print("total probe rows (counted until sample):", n_expr)
for key, vals in meta_rows.items():
    uniq = Counter(vals)
    print(f"\n[{key}] {len(uniq)} unique")
    if len(uniq) <= 12:
        print("  ", dict(uniq))
    else:
        print("   head:", dict(list(uniq.items())[:10]))
