# -*- coding: utf-8 -*-
"""Summarize GSE149614 metadata: celltype / site / patient composition."""
import gzip
import os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
META = os.path.join(ROOT, "data", "gse149614",
                    "GSE149614_HCC.metadata.updated.txt.gz")

celltype = Counter()
site = Counter()
patient = Counter()
pt_site = defaultdict(Counter)
header = None
with gzip.open(META, "rt", encoding="utf-8") as f:
    header = f.readline().rstrip("\n").split("\t")
    idx = {name: i for i, name in enumerate(header)}
    for line in f:
        p = line.rstrip("\n").split("\t")
        ct = p[idx["celltype"]]
        st = p[idx["site"]]
        pt = p[idx["patient"]]
        celltype[ct] += 1
        site[st] += 1
        patient[pt] += 1
        pt_site[pt][st] += 1

print("columns:", header)
print("\ncelltype:", dict(celltype))
print("\nsite:", dict(site))
print("\npatients (n=%d):" % len(patient))
for pt in sorted(patient):
    print(" ", pt, "total", patient[pt], dict(pt_site[pt]))
