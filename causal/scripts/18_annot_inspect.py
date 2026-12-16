# -*- coding: utf-8 -*-
"""Locate the platform table in GPL3921.annot.gz and print its header."""
import gzip
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
path = os.path.join(ROOT, "data", "gse14520", "GPL3921.annot.gz")

with gzip.open(path, "rt", encoding="utf-8", errors="replace") as f:
    in_table = False
    for i, line in enumerate(f):
        s = line.rstrip("\n")
        if s.strip() == "!platform_table_begin":
            in_table = True
            header = next(f).rstrip("\n").split("\t")
            for j, c in enumerate(header):
                print(j, c)
            # print first data row
            first = next(f).rstrip("\n").split("\t")
            print("--- first data row ---")
            for j, c in enumerate(first):
                print(j, repr(c[:120]))
            break
        if not in_table and i > 200:
            print("table begin not found in first 200 lines; sample:")
            print(s[:150])
