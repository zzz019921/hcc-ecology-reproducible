# -*- coding: utf-8 -*-
"""Download and parse GSE10141, GSE15654 series matrices (chunked, resumable)."""
import gzip
import os
import re
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
OUT = os.path.join(CAUSAL, "data", "meta_probe")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}


def head_size(url, tries=6):
    for a in range(tries):
        try:
            with urllib.request.urlopen(
                    urllib.request.Request(url, method="HEAD", headers=UA),
                    timeout=60) as r:
                return int(r.headers["Content-Length"])
        except Exception as exc:
            print(" HEAD err", repr(exc), flush=True)
            time.sleep(2)
    return None


def download(url, dst, chunk=512 * 1024, max_tries=300):
    expected = head_size(url)
    print(" expected size:", expected, flush=True)
    if not expected:
        return False
    have = os.path.getsize(dst) if os.path.exists(dst) else 0
    tries = 0
    with open(dst, "ab") as f:
        while have < expected and tries < max_tries:
            end = min(have + chunk - 1, expected - 1)
            h = dict(UA)
            h["Range"] = f"bytes={have}-{end}"
            want = end - have + 1
            try:
                with urllib.request.urlopen(
                        urllib.request.Request(url, headers=h), timeout=120) as r:
                    data = r.read()
                if len(data) == want:
                    f.write(data)
                    have += want
                    f.flush()
                    if have % (4 * 1024 * 1024) < chunk:
                        print(" size", have, "/", expected, flush=True)
                    continue
            except Exception as exc:
                print(" block err", tries, repr(exc), flush=True)
            tries += 1
            time.sleep(min(15, 2 + tries))
    return os.path.getsize(dst) == expected


for gse in ["GSE10141", "GSE15654"]:
    nnn = gse[:-3] + "nnn"
    url = (f"https://ftp.ncbi.nlm.nih.gov/geo/series/{nnn}/{gse}/matrix/"
           f"{gse}_series_matrix.txt.gz")
    dst = os.path.join(OUT, f"{gse}_series_matrix.txt.gz")
    print("=" * 60)
    print(gse, flush=True)
    ok = download(url, dst)
    print(" downloaded:", ok, os.path.getsize(dst), flush=True)
    platforms, chars, n_acc = set(), set(), 0
    with gzip.open(dst, "rt", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if line.startswith("!Series_platform_id"):
                platforms.add(line.split("\t")[1].strip('"'))
            elif line.startswith("!Sample_geo_accession"):
                n_acc = len([x for x in line.split("\t")[1:] if x.strip('"')])
            elif line.startswith("!Sample_characteristics_ch1"):
                vals = [x.strip().strip('"') for x in line.split("\t")[1:]]
                chars |= {v.split(":")[0].strip() for v in vals if ":" in v}
            elif line.startswith("!series_matrix_table_begin"):
                break
    print(" platforms:", platforms, "| n_samples:", n_acc)
    print(" fields:", sorted(chars))
