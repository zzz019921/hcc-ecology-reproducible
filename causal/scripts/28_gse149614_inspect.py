# -*- coding: utf-8 -*-
"""Inspect GSE149614 count matrix and metadata structure (streaming, no full load)."""
import gzip
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = os.path.join(ROOT, "data", "gse149614")
COUNT = os.path.join(D, "GSE149614_HCC.scRNAseq.S71915.count.txt.gz")
META = os.path.join(D, "GSE149614_HCC.metadata.updated.txt.gz")

print("=== METADATA ===")
with gzip.open(META, "rt", encoding="utf-8", errors="replace") as f:
    for i, line in enumerate(f):
        if i < 3:
            parts = line.rstrip("\n").split("\t")
            print("row", i, "ncols", len(parts), "head:", parts[:8])
        else:
            break

print("=== COUNT ===")
with gzip.open(COUNT, "rt", encoding="utf-8", errors="replace") as f:
    header = f.readline().rstrip("\n").split("\t")
    print("header ncols:", len(header), "first cells:", header[:5])
    for i in range(3):
        parts = f.readline().rstrip("\n").split("\t")
        print("gene row", i, "gene:", parts[0], "nfields:", len(parts),
              "first vals:", parts[1:6])
