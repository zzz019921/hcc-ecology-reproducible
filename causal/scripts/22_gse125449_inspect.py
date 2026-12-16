# -*- coding: utf-8 -*-
"""Inspect GSE125449 sample annotations and gene/barcode files."""
import gzip
import os

BASE = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\data\GSE125449"

for setn in ["Set1", "Set2"]:
    print("=" * 20, setn, "=" * 20)
    sp = os.path.join(BASE, f"GSE125449_{setn}_samples.txt.gz")
    with gzip.open(sp, "rt", encoding="utf-8", errors="replace") as f:
        lines = [ln.rstrip("\n") for ln in f]
    print("n lines:", len(lines))
    for ln in lines[:4]:
        print(repr(ln))
    # infer a header vs no header and cell type distribution
    with gzip.open(os.path.join(BASE, f"GSE125449_{setn}_barcodes.tsv.gz"),
                   "rt", encoding="utf-8", errors="replace") as f:
        nb = sum(1 for _ in f)
    with gzip.open(os.path.join(BASE, f"GSE125449_{setn}_genes.tsv.gz"),
                   "rt", encoding="utf-8", errors="replace") as f:
        ng = sum(1 for _ in f)
    print("barcodes(cells):", nb, "genes:", ng)
    # tabulate a likely label column
    if len(lines) == nb:
        from collections import Counter
        print("label counts:", Counter(lines))
    else:
        # has header
        cols = list(zip(*[ln.split("\t") for ln in lines]))
        for j, col in enumerate(cols):
            uniq = set(col)
            if 1 < len(uniq) <= 30:
                from collections import Counter
                print("column", j, Counter(col))
