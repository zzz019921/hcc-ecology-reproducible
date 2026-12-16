# -*- coding: utf-8 -*-
"""Robust download of GSE149614 metadata + count matrix (size check, resume, retry)."""
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "gse149614")
os.makedirs(OUT, exist_ok=True)

BASE = ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE149nnn/GSE149614/"
        "suppl")
FILES = [
    "GSE149614_HCC.metadata.updated.txt.gz",
    "GSE149614_HCC.scRNAseq.S71915.count.txt.gz",
]


def expected_size(url):
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return int(resp.headers["Content-Length"])


def robust_download(url, dst, max_tries=12):
    expected = expected_size(url)
    for attempt in range(1, max_tries + 1):
        have = os.path.getsize(dst) if os.path.exists(dst) else 0
        if have == expected:
            return True
        headers = {"User-Agent": "Mozilla/5.0"}
        if have > 0:
            headers["Range"] = f"bytes={have}-"
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=300) as resp, open(dst, "ab") as f:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
        except Exception as exc:
            print("attempt", attempt, "error:", repr(exc), flush=True)
            time.sleep(3)
        now = os.path.getsize(dst) if os.path.exists(dst) else 0
        print("progress", os.path.basename(dst), now, "/", expected, flush=True)
    return os.path.exists(dst) and os.path.getsize(dst) == expected


for name in FILES:
    dst = os.path.join(OUT, name)
    ok = robust_download(BASE + "/" + name, dst)
    if not ok:
        raise SystemExit(f"incomplete {name}; will resume next run")
    print("verified", name, os.path.getsize(dst), flush=True)

print("GSE149614 DOWNLOAD COMPLETE")
