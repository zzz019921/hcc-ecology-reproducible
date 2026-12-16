# -*- coding: utf-8 -*-
"""Diagnose NCBI Range support and connection behavior."""
import urllib.request

URL = ("https://ftp.ncbi.nlm.nih.gov/geo/series/GSE76nnn/GSE76427/matrix/"
       "GSE76427_series_matrix.txt.gz")
UA = {"User-Agent": "Mozilla/5.0"}

# HEAD
req = urllib.request.Request(URL, method="HEAD", headers=UA)
with urllib.request.urlopen(req, timeout=60) as r:
    print("HEAD status:", r.status)
    print("Accept-Ranges:", r.headers.get("Accept-Ranges"))
    print("Content-Length:", r.headers.get("Content-Length"))

# small Range
h = dict(UA)
h["Range"] = "bytes=4359581-4359600"
req = urllib.request.Request(URL, headers=h)
with urllib.request.urlopen(req, timeout=60) as r:
    data = r.read()
    print("\nRange status:", r.status, "(206=partial OK)")
    print("Content-Range:", r.headers.get("Content-Range"))
    print("returned bytes:", len(data))
