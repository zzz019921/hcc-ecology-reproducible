# -*- coding: utf-8 -*-
"""List raw matrix directory links for GSE10141 and GSE15654."""
import re
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
for gse in ["GSE10141", "GSE15654"]:
    nnn = gse[:-3] + "nnn"
    for sub in ("matrix", ""):
        url = f"https://ftp.ncbi.nlm.nih.gov/geo/series/{nnn}/{gse}/{sub}"
        if sub == "":
            url = url.rstrip("/")
        try:
            html = urllib.request.urlopen(
                urllib.request.Request(url, headers=UA), timeout=90).read().decode(
                "utf-8", "replace")
        except Exception as exc:
            print(gse, sub, "ERR", repr(exc))
            continue
        print("=" * 60)
        print(url)
        for h in re.findall(r'href="([^"]+)"', html):
            if h not in ("../", "/"):
                print("  ", h)
