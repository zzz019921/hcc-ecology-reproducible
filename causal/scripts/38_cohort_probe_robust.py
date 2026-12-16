# -*- coding: utf-8 -*-
"""Robustly download candidate series matrices (resume/retry), then parse headers."""
import gzip
import os
import re
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
OUT = os.path.join(CAUSAL, "data", "meta_probe")
os.makedirs(OUT, exist_ok=True)

CANDIDATES = ["GSE76427", "GSE54236", "GSE112790", "GSE10141", "GSE15654"]
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, binary=True, timeout=120, tries=6):
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read() if binary else r.read().decode("utf-8", "replace")
        except Exception as exc:
            print("  GET error", attempt, repr(exc), flush=True)
            time.sleep(3)
    raise RuntimeError("GET failed: " + url)


def robust_download(url, dst, max_tries=200, chunk=512 * 1024):
    # expected size
    expected = None
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, method="HEAD", headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                expected = int(r.headers["Content-Length"])
            break
        except Exception as exc:
            print("  HEAD error", repr(exc), flush=True)
            time.sleep(2)
    if expected is None:
        return False
    have = os.path.getsize(dst) if os.path.exists(dst) else 0
    tries = 0
    with open(dst, "ab") as f:
        while have < expected and tries < max_tries:
            end = min(have + chunk - 1, expected - 1)
            headers = dict(UA)
            headers["Range"] = f"bytes={have}-{end}"
            want = end - have + 1
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                if len(data) == want:
                    f.write(data)
                    have += want
                    f.flush()
                    if have % (4 * 1024 * 1024) < chunk:
                        print("  size", have, "/", expected, flush=True)
                    continue
                print("  short read", len(data), "want", want, flush=True)
            except Exception as exc:
                print("  block error", tries, repr(exc), flush=True)
            tries += 1
            time.sleep(min(15, 2 + tries))
    return os.path.exists(dst) and os.path.getsize(dst) == expected


for gse in CANDIDATES:
    nnn = gse[:-3] + "nnn"
    mdir = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{nnn}/{gse}/matrix/"
    print("=" * 70)
    print(gse, flush=True)
    html = get(mdir, binary=False)
    files = [x for x in re.findall(r'href="([^"]+)"', html)
             if x.endswith(".txt.gz")]
    print(" matrix files:", files)
    if not files:
        continue
    dst = os.path.join(OUT, files[0])
    ok = robust_download(mdir + files[0], dst)
    print(" downloaded:", ok, os.path.getsize(dst), flush=True)
    with gzip.open(dst, "rt", encoding="utf-8", errors="replace") as fh:
        platforms, chars, n_acc = set(), set(), 0
        for line in fh:
            if line.startswith("!Series_platform_id"):
                platforms.add(line.split("\t")[1].strip('"'))
            elif line.startswith("!Series_geo_accession"):
                n_acc = len([x for x in line.split("\t")[1:] if x.strip('"')])
            elif line.startswith("!Sample_characteristics_ch1"):
                vals = [x.strip('"') for x in line.split("\t")[1:]]
                chars |= {v.split(":")[0].strip() for v in vals if ":" in v}
            elif line.startswith("!series_matrix_table_begin"):
                break
    print(" platform(s):", platforms, "| n_samples:", n_acc)
    print(" characteristic fields:", sorted(chars))

print("PROBE COMPLETE")
