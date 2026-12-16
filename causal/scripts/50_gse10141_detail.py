# -*- coding: utf-8 -*-
"""GSE10141 detail: survival coding, sample type, platform, value range."""
import gzip
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
P = os.path.join(CAUSAL, "data", "meta_probe",
                 "GSE10141_series_matrix.txt.gz")

samples = []
chars = {}
expr_header = None
first = None
nprobe = 0
with gzip.open(P, "rt", encoding="utf-8", errors="replace") as fh:
    for line in fh:
        if line.startswith("!Sample_geo_accession"):
            samples = [x.strip().strip('"') for x in line.split("\t")[1:]]
        elif line.startswith("!Sample_characteristics_ch1"):
            vals = [x.strip().strip('"') for x in line.split("\t")[1:]]
            key = vals[0].split(":")[0].strip()
            chars[key] = [v.split(":", 1)[1].strip() if ":" in v else v
                          for v in vals]
        elif line.startswith("!series_matrix_table_begin"):
            expr_header = [x.strip().strip('"') for x in
                           fh.readline().rstrip("\n").split("\t")]
            for dl in fh:
                if dl.startswith("!series_matrix_table_end"):
                    break
                nprobe += 1
                if first is None:
                    first = dl.rstrip("\n").split("\t")
            break
print("n samples:", len(samples), "| probes:", nprobe,
      "| expr cols:", len(expr_header))
print("first probe:", first[0], "| values:", first[1:5])
for k, v in chars.items():
    c = Counter(v)
    print(f"\n[{k}] {len(c)} unique")
    print("  ", dict(list(c.items())[:10]))
