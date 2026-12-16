# -*- coding: utf-8 -*-
"""Inspect GSE14520 clinical supplement, series matrix and platform annotation."""
import gzip
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "gse14520")


def open_text(name):
    return gzip.open(os.path.join(DATA, name), "rt", encoding="utf-8",
                     errors="replace")


print("########## Extra Supplement (clinical) ##########")
with open_text("GSE14520_Extra_Supplement.txt.gz") as f:
    for i, line in enumerate(f):
        if i < 6:
            print(repr(line.rstrip("\n")))
        else:
            break
    # count rows
    n = sum(1 for _ in f) + 6
print("total lines approx:", n)

print("\n########## Series matrix ##########")
with open_text("GSE14520-GPL3921_series_matrix.txt.gz") as f:
    sample_meta = []
    n_table_rows = 0
    n_samples = 0
    in_table = False
    for line in f:
        line = line.rstrip("\n")
        if line.startswith("!Sample_") and not in_table:
            sample_meta.append(line)
        if line.startswith("!series_matrix_table_begin"):
            in_table = True
            continue
        if line.startswith("!series_matrix_table_end"):
            break
        if in_table:
            n_table_rows += 1
            if n_table_rows == 1:
                n_samples = len(line.split("\t")) - 1
                print("table header (first 4 fields):", line.split("\t")[:4])
print("sample metadata lines:", len(sample_meta))
for m in sample_meta:
    if m.startswith(("!Sample_geo_accession", "!Sample_title", "!Sample_source_name_ch1")):
        print(m[:200])
print("expression rows (incl header):", n_table_rows, "samples:", n_samples)

print("\n########## Platform annotation ##########")
with open_text("GPL3921.annot.gz") as f:
    header = None
    for i, line in enumerate(f):
        if line.startswith("#"):
            continue
        header = line.rstrip("\n").split("\t")
        break
print("annotation columns:")
for j, c in enumerate(header):
    print("  ", j, c)
