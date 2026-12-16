# -*- coding: utf-8 -*-
"""Download GSE14520 expression series matrix, clinical supplement and platform annotation."""
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "gse14520")
os.makedirs(OUT, exist_ok=True)

BASE = "https://ftp.ncbi.nlm.nih.gov/geo"
FILES = [
    ("series/GSE14nnn/GSE14520/suppl/GSE14520_Extra_Supplement.txt.gz",
     "GSE14520_Extra_Supplement.txt.gz"),
    ("series/GSE14nnn/GSE14520/matrix/GSE14520-GPL3921_series_matrix.txt.gz",
     "GSE14520-GPL3921_series_matrix.txt.gz"),
    ("platforms/GPL3nnn/GPL3921/annot/GPL3921.annot.gz",
     "GPL3921.annot.gz"),
]

for rel, name in FILES:
    url = BASE + "/" + rel
    dst = os.path.join(OUT, name)
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        print("exists", name, os.path.getsize(dst))
        continue
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = resp.read()
    with open(dst, "wb") as f:
        f.write(data)
    print("downloaded", name, len(data))
