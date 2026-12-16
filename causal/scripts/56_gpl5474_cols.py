# -*- coding: utf-8 -*-
"""Inspect GPL5474 platform table columns and first data rows."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
P = os.path.join(CAUSAL, "data", "platform", "GPL5474_platform.soft.txt")

with open(P, "r", encoding="utf-8", errors="replace") as fh:
    lines = fh.read().splitlines()

cols = []
data_start = None
for i, ln in enumerate(lines):
    if ln.startswith("#"):
        cols.append((i, ln))
        if data_start is None:
            data_start = i
print("column definitions:")
for i, c in cols:
    print(" ", i, c)
print("\nfirst 3 data rows:")
for j in range(data_start + 1, data_start + 4):
    print(" ", lines[j])
