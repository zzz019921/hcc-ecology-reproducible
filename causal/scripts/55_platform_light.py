# -*- coding: utf-8 -*-
"""Fetch lightweight platform-only SOFT tables via GEO query endpoint."""
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
OUT = os.path.join(CAUSAL, "data", "platform")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}

for gpl in ["GPL5474", "GPL8432"]:
    url = (f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={gpl}"
           "&targ=self&form=text&view=full")
    dst = os.path.join(OUT, f"{gpl}_platform.soft.txt")
    print("=" * 60, gpl)
    ok = False
    for a in range(6):
        try:
            with urllib.request.urlopen(
                    urllib.request.Request(url, headers=UA), timeout=180) as r:
                data = r.read()
            with open(dst, "wb") as f:
                f.write(data)
            ok = True
            print(" bytes:", len(data))
            break
        except Exception as exc:
            print(" err", a, repr(exc), flush=True)
            time.sleep(4)
    if ok:
        text = data.decode("utf-8", "replace")
        lines = text.splitlines()
        print(" first lines:", lines[:4])
        # find platform table header
        for i, ln in enumerate(lines):
            if ln.startswith("#") :
                print(" table header:", ln)
                print(" first row  :", lines[i + 1])
                break
