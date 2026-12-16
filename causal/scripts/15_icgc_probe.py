# -*- coding: utf-8 -*-
"""Download ICGC LIRI-JP donor clinical file and inspect survival fields."""
import gzip
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUTDIR = os.path.join(ROOT, "data", "icgc")
os.makedirs(OUTDIR, exist_ok=True)

URL = ("https://dcc.icgc.org/api/v1/download?fn=/release_28/Projects/"
       "LIRI-JP/donor.LIRI-JP.tsv.gz")
OUT = os.path.join(OUTDIR, "donor.LIRI-JP.tsv.gz")

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=120) as resp:
    data = resp.read()
with open(OUT, "wb") as f:
    f.write(data)
print("downloaded bytes:", len(data))

with gzip.open(OUT, "rt", encoding="utf-8", errors="replace") as f:
    header = f.readline().rstrip("\n").split("\t")
    rows = [line.rstrip("\n").split("\t") for line in f]
print("n rows:", len(rows))
print("columns:")
for c in header:
    print("  ", c)
