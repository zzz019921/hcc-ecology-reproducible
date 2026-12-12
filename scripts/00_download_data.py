#!/usr/bin/env python3
"""Resumable downloader for the public GEO files used in the study.

Records the access date to docs/provenance_log.csv. Large files are kept out of
git (see .gitignore). Run from the repository root.
"""
import os, time, csv, urllib.request, ssl, datetime

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(REPO, "data")
LOG = os.path.join(REPO, "docs", "provenance_log.csv")
os.makedirs(DATA, exist_ok=True)

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# (url, relative output path). Per-sample Visium files avoid the 471 MB bundle.
SAMPLES = [
    ("GSM8627601", "A009N"), ("GSM8627602", "A009T1"), ("GSM8627603", "A009T2"),
    ("GSM8627604", "A009T3"), ("GSM8627605", "A009T4"), ("GSM8627606", "A009T5"),
    ("GSM8627607", "B0013T1"), ("GSM8627608", "B0013T2"), ("GSM8627609", "B0013T3"),
    ("GSM8627610", "B0013T4"), ("GSM8627611", "B013T5"),
    ("GSM8627612", "C004T1P"), ("GSM8627613", "C004T1R"),
    ("GSM8627614", "C008T1"), ("GSM8627615", "C008T2"),
    ("GSM8627616", "C008T3"), ("GSM8627617", "C008T4"),
]
FILES = ["barcodes.tsv.gz", "features.tsv.gz", "matrix.mtx.gz",
         "tissue_positions_list.csv.gz", "scalefactors_json.json.gz"]

JOBS = []
for gsm, region in SAMPLES:
    base = f"https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM8627nnn/{gsm}/suppl/{gsm}_{region}_"
    for f in FILES:
        JOBS.append((base + f, os.path.join("GSE281759", f"{region}_{f}")))

def fetch(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return "skip"
    tmp = dst + ".part"
    existing = os.path.getsize(tmp) if os.path.exists(tmp) else 0
    req = urllib.request.Request(url)
    if existing:
        req.add_header("Range", f"bytes={existing}-")
    with urllib.request.urlopen(req, context=ctx, timeout=60) as r:
        with open(tmp, "ab" if existing else "wb") as fh:
            while True:
                chunk = r.read(1024 * 1024)
                if not chunk:
                    break
                fh.write(chunk)
    os.replace(tmp, dst)
    return "ok"

new_rows = []
for url, rel in JOBS:
    dst = os.path.join(DATA, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    status = fetch(url, dst)
    if status == "ok":
        new_rows.append([datetime.date.today().isoformat(), rel, url, os.path.getsize(dst)])
    print(rel, status, flush=True)

if new_rows:
    exists = os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if not exists:
            w.writerow(["access_date", "file", "url", "bytes"])
        w.writerows(new_rows)
print("download step complete")
