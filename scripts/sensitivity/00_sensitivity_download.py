# -*- coding: utf-8 -*-
"""Robust parallel downloader for the GSE281759 Visium files.

The NCBI link is ~9-10 KB/s per TCP connection but aggregates across parallel
connections; more than ~8 concurrent connections triggers HTTP 503, so we use
8 workers, 1 MB byte-range chunks, exponential back-off on 503/errors, size
verification and resumable per-chunk files. All five per-sample files are
fetched into data/GSE281759 and accesses are appended to the provenance log.
"""
import os
import csv
import time
import ssl
import datetime
import urllib.request
import concurrent.futures

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "data", "GSE281759")
PROV = os.path.join(ROOT, "docs", "provenance_log.csv")
os.makedirs(DATA, exist_ok=True)

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE

WORKERS = 8
BLOCK = 1024 * 1024
MAX_ATTEMPTS = 25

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


def url_for(gsm, region, fname):
    base = f"https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM8627nnn/{gsm}/suppl/{gsm}_{region}_"
    return base + fname


def head_size(url):
    for attempt in range(MAX_ATTEMPTS):
        try:
            req = urllib.request.Request(url, method="HEAD")
            with urllib.request.urlopen(req, context=CTX, timeout=45) as r:
                return int(r.headers["Content-Length"])
        except Exception:
            time.sleep(min(2 + attempt * 1.5, 20))
    raise RuntimeError("HEAD failed " + url)


def block_job(url, bpath, start, end):
    expected = end - start + 1
    if os.path.exists(bpath) and os.path.getsize(bpath) == expected:
        return "skip"
    tmp = bpath + ".tmp"
    for attempt in range(MAX_ATTEMPTS):
        try:
            req = urllib.request.Request(url)
            req.add_header("Range", f"bytes={start}-{end}")
            with urllib.request.urlopen(req, context=CTX, timeout=90) as r:
                if r.status != 206:
                    raise RuntimeError(f"status {r.status}")
                with open(tmp, "wb") as fh:
                    while True:
                        c = r.read(65536)
                        if not c:
                            break
                        fh.write(c)
            if os.path.getsize(tmp) == expected:
                os.replace(tmp, bpath)
                return "ok"
        except Exception:
            time.sleep(min(2 + attempt * 1.5, 20))
    if os.path.exists(tmp):
        try:
            os.remove(tmp)
        except OSError:
            pass
    return "FAIL"


# build the chunk list, skipping whole files already present with correct size
jobs = []
file_meta = []
for gsm, region in SAMPLES:
    for fname in FILES:
        url = url_for(gsm, region, fname)
        dst = os.path.join(DATA, f"{region}_{fname}")
        size = head_size(url)
        if os.path.exists(dst) and os.path.getsize(dst) == size:
            print("file present", os.path.basename(dst), flush=True)
            continue
        bdir = dst + ".blocks"
        os.makedirs(bdir, exist_ok=True)
        file_meta.append((dst, bdir, size))
        pos, bi = 0, 0
        while pos < size:
            e = min(pos + BLOCK, size) - 1
            jobs.append((url, os.path.join(bdir, f"b{bi:05d}"), pos, e))
            pos = e + 1
            bi += 1

print("files to assemble:", len(file_meta), "chunks:", len(jobs), flush=True)
fails = []
done_n = 0
with concurrent.futures.ThreadPoolExecutor(WORKERS) as ex:
    futs = [ex.submit(block_job, *j) for j in jobs]
    for fut in concurrent.futures.as_completed(futs):
        st = fut.result()
        done_n += 1
        if st == "FAIL":
            fails.append(done_n)
        if done_n % 20 == 0 or done_n == len(jobs):
            print(f"{done_n}/{len(jobs)} chunks (fails {len(fails)})", flush=True)

assembled = []
for dst, bdir, size in file_meta:
    nblocks = (size + BLOCK - 1) // BLOCK
    names = [f"b{i:05d}" for i in range(nblocks)]
    ok = all(os.path.exists(os.path.join(bdir, n))
             and os.path.getsize(os.path.join(bdir, n)) > 0 for n in names)
    if not ok:
        print("INCOMPLETE", dst, flush=True)
        continue
    with open(dst, "wb") as out:
        for n in names:
            with open(os.path.join(bdir, n), "rb") as fh:
                while True:
                    c = fh.read(1024 * 1024)
                    if not c:
                        break
                    out.write(c)
    if os.path.getsize(dst) != size:
        print("SIZE MISMATCH", dst, flush=True)
        continue
    for n in names:
        os.remove(os.path.join(bdir, n))
    os.rmdir(bdir)
    assembled.append([datetime.date.today().isoformat(),
                      os.path.relpath(dst, ROOT), size])
    print("assembled", os.path.basename(dst), size, flush=True)

if assembled:
    exists = os.path.exists(PROV)
    with open(PROV, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        if not exists:
            w.writerow(["access_date", "file", "bytes"])
        w.writerows(assembled)

print("FAILS:", len(fails), "ASSEMBLED:", len(assembled), flush=True)
if fails:
    raise SystemExit(1)
print("DOWNLOAD COMPLETE", flush=True)
