# -*- coding: utf-8 -*-
"""Probe candidate HCC survival cohorts: ftp listing + series-matrix header."""
import gzip
import io
import re
import urllib.request

CANDIDATES = ["GSE76427", "GSE54236", "GSE112790", "GSE10141", "GSE15654"]
UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url, binary=False, timeout=90):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


def listing(url):
    try:
        html = fetch(url)
    except Exception as exc:
        return ["ERROR " + repr(exc)]
    return re.findall(r'href="([^"]+)"', html)


for gse in CANDIDATES:
    nnn = gse[:-3] + "nnn"
    root = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{nnn}/{gse}/"
    print("=" * 80)
    print(gse, root)
    print(" root:", [x for x in listing(root) if x not in ("../", "/")])
    mdir = root + "matrix/"
    files = [x for x in listing(mdir) if x.endswith(".txt.gz")]
    print(" matrix files:", files)
    if not files:
        continue
    try:
        gz = fetch(mdir + files[0], binary=True)
        text = gzip.decompress(gz).decode("utf-8", "replace")
    except Exception as exc:
        print(" matrix read ERROR:", repr(exc))
        continue
    n_accession = 0
    platforms, chars = set(), set()
    for line in text.splitlines():
        if line.startswith("!Series_platform_id"):
            platforms.add(line.split("\t")[1].strip('"'))
        elif line.startswith("!Series_geo_accession"):
            n_accession = len([x for x in line.split("\t")[1:] if x.strip('"')])
        elif line.startswith("!Sample_characteristics_ch1"):
            vals = [x.strip('"') for x in line.split("\t")[1:]]
            keys = {v.split(":")[0].strip() for v in vals if ":" in v}
            chars |= keys
    print(" platform(s):", platforms, "| n_samples:", n_accession)
    print(" characteristic fields:", sorted(chars))
