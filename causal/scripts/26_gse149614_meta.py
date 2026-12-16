# -*- coding: utf-8 -*-
"""Inspect GSE149614 updated metadata."""
import gzip
import os
from collections import Counter

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
path = os.path.join(ROOT, "data", "gse149614",
                    "GSE149614_HCC.metadata.updated.txt.gz")

with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
    df = pd.read_csv(f, sep="\t")
print("shape:", df.shape)
print("columns:", list(df.columns))
for c in df.columns:
    uniq = df[c].dropna().unique()
    if 1 < len(uniq) <= 40:
        print("\n", c, "->", Counter(df[c].dropna()))
