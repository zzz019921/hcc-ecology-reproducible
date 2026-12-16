# -*- coding: utf-8 -*-
"""Download GPL5474 and GPL8432 annotations (chunked, resumable)."""
import gzip
import os
import re
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
OUT = os.path.join(CAUSAL, "data", "platform")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, binary=True, tries=4):
    for a in range(tries):
        try:
            with urllib.request.urlopen(
                    urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read() if binary else r.read().decode("utf-8", "replace")
        except Exception as exc:
            print(" err", a, repr(exc), flush=True)
            time.sleep(2)
    return None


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
    print(" expected:", expected, flush=True)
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


for gpl in ["GPL5474", "GPL8432"]:
    nnn = gpl[:-3] + "nnn"
    base = f"https://ftp.ncbi.nlm.nih.gov/geo/platforms/{nnn}/{gpl}/"
    print("=" * 60, gpl)
    html = get(base + "annot/", binary=False)
    if html is None:
        print(" no annot dir")
        continue
    files = [x for x in re.findall(r'href="([^"]+)"', html) if x.endswith(".gz")]
    print(" annot files:", files)
    for fn in files:
        dst = os.path.join(OUT, fn)
        ok = download(base + "annot/" + fn, dst)
        print(" ", fn, ok, os.path.getsize(dst), flush=True)
