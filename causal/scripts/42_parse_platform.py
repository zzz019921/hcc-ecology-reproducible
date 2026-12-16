# -*- coding: utf-8 -*-
"""Inspect GPL10558 annotation columns and build probe->symbol map."""
import gzip
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
P = os.path.join(CAUSAL, "data", "platform", "GPL10558.annot.gz")

header = None
example = None
nrows = 0
with gzip.open(P, "rt", encoding="utf-8", errors="replace") as fh:
    for line in fh:
        if line.startswith("ID\t"):
            header = line.rstrip("\n").split("\t")
            example = fh.readline().rstrip("\n").split("\t")
            break
print("n columns:", len(header))
for i, h in enumerate(header):
    tag = ""
    if h.lower() in ("id", "symbol", "gene", "genome_build", "entrez_gene",
                     "refseq_id", "gb_acc", "species"):
        tag = " <== " + (example[i] if i < len(example) else "")
    print(f"{i:2d} {h}{tag}")

# locate symbol column
sym_idx = header.index("Symbol") if "Symbol" in header else None
id_idx = header.index("ID")
print("\nID col:", id_idx, "| Symbol col:", sym_idx)
print("example row ID:", example[id_idx], "| Symbol:", example[sym_idx])
