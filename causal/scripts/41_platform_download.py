# -*- coding: utf-8 -*-
"""Download platform annotation (probe->gene) for GSE76427 (GPL10558)."""
import os
import re
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
OUT = os.path.join(CAUSAL, "data", "platform")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, binary=True, tries=6):
    for a in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read() if binary else r.read().decode("utf-8", "replace")
        except Exception as exc:
            print(" GET error", a, repr(exc), flush=True)
            time.sleep(3)
    raise RuntimeError("GET failed " + url)


base = "https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPL10nnn/GPL10558/"
html = get(base + "annot/", binary=False)
links = re.findall(r'href="([^"]+)"', html)
files = [x for x in links if x.endswith(".gz")]
print("annot files:", files)


def chunked_download(url, dst, chunk=512 * 1024, max_tries=300):
    expected = int(get(url[:url.rfind('/') + 1] and url, binary=False) and 0) if False else None
    # HEAD for size
    for a in range(6):
        try:
            req = urllib.request.Request(url, method="HEAD", headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                expected = int(r.headers["Content-Length"])
            break
        except Exception as exc:
            print(" HEAD error", repr(exc), flush=True)
            time.sleep(2)
    have = os.path.getsize(dst) if os.path.exists(dst) else 0
    tries = 0
    with open(dst, "ab") as f:
        while have < expected and tries < max_tries:
            end = min(have + chunk - 1, expected - 1)
            h = dict(UA)
            h["Range"] = f"bytes={have}-{end}"
            want = end - have + 1
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=h),
                                            timeout=120) as r:
                    data = r.read()
                if len(data) == want:
                    f.write(data)
                    have += want
                    f.flush()
                    if have % (8 * 1024 * 1024) < chunk:
                        print(" size", have, "/", expected, flush=True)
                    continue
            except Exception as exc:
                print(" block error", tries, repr(exc), flush=True)
            tries += 1
            time.sleep(min(15, 2 + tries))
    return os.path.getsize(dst) == expected


for fn in files:
    dst = os.path.join(OUT, fn)
    ok = chunked_download(base + "annot/" + fn, dst)
    print(fn, "downloaded:", ok, os.path.getsize(dst), flush=True)
