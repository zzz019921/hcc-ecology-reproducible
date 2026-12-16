# -*- coding: utf-8 -*-
"""Lightweight probe: matrix file sizes for GSE10141/GSE15654 and GSE54236 detail."""
import gzip
import os
import re
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)


def get(url, binary=True, tries=4):
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA),
                                        timeout=90) as r:
                return r.read() if binary else r.read().decode("utf-8", "replace")
        except Exception as exc:
            print(" err", a, repr(exc), flush=True)
    return None


for gse in ["GSE10141", "GSE15654"]:
    nnn = gse[:-3] + "nnn"
    mdir = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{nnn}/{gse}/matrix/"
    html = get(mdir, binary=False)
    print("=" * 60)
    print(gse)
    if html:
        # file rows with size text
        for m in re.finditer(r'href="([^"]+\.txt\.gz)"[^>]*>.+?</a></td><td[^>]*>([\d.]+[KMG]?)</td>',
                             html, re.S):
            print("  ", m.group(1), m.group(2))
        if not re.search(r"\.txt\.gz", html):
            print("  links:", re.findall(r'href="([^"]+)"', html))

# GSE54236: inspect tissue types and any event-like fields
print("=" * 60)
print("GSE54236 detail")
p = os.path.join(CAUSAL, "data", "meta_probe", "GSE54236_series_matrix.txt.gz")
samples = []
chars = {}
with gzip.open(p, "rt", encoding="utf-8", errors="replace") as fh:
    for line in fh:
        if line.startswith("!Sample_geo_accession"):
            samples = [x.strip().strip('"') for x in line.split("\t")[1:]]
        elif line.startswith("!Sample_characteristics_ch1"):
            vals = [x.strip().strip('"') for x in line.split("\t")[1:]]
            key = vals[0].split(":")[0].strip()
            chars[key] = [v.split(":", 1)[1].strip() if ":" in v else v
                          for v in vals]
        elif line.startswith("!series_matrix_table_begin"):
            break
print("n samples:", len(samples))
for k, v in chars.items():
    uniq = {}
    for x in v:
        uniq[x] = uniq.get(x, 0) + 1
    print(f" [{k}] {len(uniq)} unique:", dict(list(uniq.items())[:8]))
