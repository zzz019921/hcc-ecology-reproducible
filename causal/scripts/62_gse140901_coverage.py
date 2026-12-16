# -*- coding: utf-8 -*-
"""Download GPL19965 (NanoString PanCancer Immune) and check program coverage."""
import os
import re
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
OUT = os.path.join(CAUSAL, "data", "platform")
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}

gpl = "GPL19965"
url = (f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={gpl}"
       "&targ=self&form=text&view=full")
dst = os.path.join(OUT, f"{gpl}_platform.soft.txt")
for a in range(6):
    try:
        with urllib.request.urlopen(
                urllib.request.Request(url, headers=UA), timeout=180) as r:
            data = r.read()
        with open(dst, "wb") as f:
            f.write(data)
        break
    except Exception as exc:
        print("err", a, repr(exc), flush=True)
        time.sleep(4)

lines = data.decode("utf-8", "replace").splitlines()
hdr = [ln for ln in lines if ln.startswith("#")]
last_h = max(i for i, ln in enumerate(lines) if ln.startswith("#"))
print("platform columns:")
for h in hdr:
    print(" ", h)
# find symbol column index
colnames = [h[1:].split("=")[0].strip() for h in hdr]
sym_i = None
for cand in ("Gene symbol", "Symbol", "Gene", "ID"):
    if cand in colnames:
        sym_i = colnames.index(cand)
        print("using column:", cand, "index", sym_i)
        break
symbols = set()
for ln in lines[last_h + 1:]:
    f = ln.split("\t")
    if len(f) > sym_i:
        for part in re.split(r"\s?//\s?|///", f[sym_i]):
            s = part.strip()
            if s:
                symbols.add(s)
print("total gene symbols on panel:", len(symbols))

PROGRAMS = {
    "LIPID_CORE": ["APOC1", "SCD", "CD36", "PLIN2", "DGAT2", "CYP2E1", "AKR1B10"],
    "CD8_CYTOTOXIC": ["CD8A", "CD8B", "PRF1", "GZMA", "GZMB", "CCL5"],
    "LCN2_BARRIER": ["LCN2", "SPP1", "POSTN", "FAP", "COL1A1", "COL3A1",
                     "TGFB1", "LOX", "MMP2"],
    "FABP5_TAM": ["FABP5", "SPP1", "TREM2", "APOE", "C1QA", "C1QB", "C1QC",
                  "FOLR2", "CD163", "MRC1"],
    "SLC7A11_MYELOID": ["SLC7A11", "MPO", "ELANE", "S100A8", "S100A9",
                        "S100A12", "FCGR3B", "CSF3R", "CXCR2"],
    "GPX4_REDOX": ["GPX4", "GCLC", "GCLM", "GSS", "NQO1", "TXNRD1", "HMOX1"],
}
print("\ncoverage by program:")
for name, genes in PROGRAMS.items():
    present = [g for g in genes if g in symbols]
    missing = [g for g in genes if g not in symbols]
    print(f"  {name}: {len(present)}/{len(genes)} present; missing={missing}")
