# -*- coding: utf-8 -*-
"""Robust download of GSE238264_RAW.tar with size verification + resume, then extract."""
import os
import tarfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BASEDIR = os.path.join(ROOT, "data", "gse238264")
RAW = os.path.join(BASEDIR, "raw")
EXT = os.path.join(BASEDIR, "extracted")
os.makedirs(RAW, exist_ok=True)
os.makedirs(EXT, exist_ok=True)

RAW_NAME = "GSE238264_RAW.tar"
URL = ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE238nnn/GSE238264/"
       "suppl/" + RAW_NAME)
raw_path = os.path.join(RAW, RAW_NAME)


def expected_size():
    req = urllib.request.Request(URL, method="HEAD",
                                 headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return int(resp.headers["Content-Length"])


def robust_download(path, expected, max_tries=8):
    for attempt in range(1, max_tries + 1):
        have = os.path.getsize(path) if os.path.exists(path) else 0
        if have == expected:
            return True
        headers = {"User-Agent": "Mozilla/5.0"}
        if have > 0:
            headers["Range"] = f"bytes={have}-"
        req = urllib.request.Request(URL, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=300) as resp, open(path, "ab") as f:
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
        except Exception as exc:  # transient errors: retry/resume
            print("attempt", attempt, "error:", repr(exc), flush=True)
            time.sleep(3)
        now = os.path.getsize(path) if os.path.exists(path) else 0
        print("attempt", attempt, "size:", now, "/", expected, flush=True)
    return os.path.exists(path) and os.path.getsize(path) == expected


ok = robust_download(raw_path, expected_size())
if not ok:
    raise SystemExit("download incomplete after retries; will resume next run")
print("download verified:", os.path.getsize(raw_path), flush=True)

# First layer: RAW.tar -> patient tar.gz
inner_tars = []
with tarfile.open(raw_path, "r:") as tar:
    for member in tar.getmembers():
        if member.isfile() and member.name.endswith(".tar.gz"):
            tar.extract(member, EXT)
            inner_tars.append(os.path.join(EXT, member.name))
print("inner archives:", len(inner_tars), flush=True)

# Second layer: each patient archive -> its own folder
for tgz in inner_tars:
    patient = os.path.basename(tgz).replace(".tar.gz", "")
    out_p = os.path.join(EXT, patient)
    os.makedirs(out_p, exist_ok=True)
    with tarfile.open(tgz, "r:gz") as tar:
        tar.extractall(out_p)
    print("extracted", patient, flush=True)

print("GSE238264 DOWNLOAD/EXTRACT COMPLETE")
