# -*- coding: utf-8 -*-
"""List platform root files for GPL5474 and GPL8432."""
import re
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
for gpl in ["GPL5474", "GPL8432"]:
    nnn = gpl[:-3] + "nnn"
    url = f"https://ftp.ncbi.nlm.nih.gov/geo/platforms/{nnn}/{gpl}/"
    html = urllib.request.urlopen(
        urllib.request.Request(url, headers=UA), timeout=90).read().decode(
        "utf-8", "replace")
    print("=" * 60, gpl)
    for h in re.findall(r'href="([^"]+)"', html):
        if h not in ("../", "/"):
            print("  ", h)
