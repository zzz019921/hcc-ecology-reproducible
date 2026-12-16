# -*- coding: utf-8 -*-
"""Print platform IDs/titles for GSE10141 and check GSE15654 download."""
import gzip
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
MP = os.path.join(CAUSAL, "data", "meta_probe")

for gse in ["GSE10141", "GSE15654"]:
    p = os.path.join(MP, f"{gse}_series_matrix.txt.gz")
    if not os.path.exists(p):
        print(gse, "missing")
        continue
    print("=" * 50, gse)
    with gzip.open(p, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("!Series_platform_id") or \
               line.startswith("!Series_title") or \
               line.startswith("!Platform_title"):
                print(" ", line.rstrip())
            if line.startswith("!series_matrix_table_begin"):
                break
