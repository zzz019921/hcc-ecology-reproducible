# -*- coding: utf-8 -*-
import os, gzip, glob, urllib.request, ssl, datetime
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 1) real mouse cell counts from barcodes
md=os.path.join(ROOT,"data","GSE232182")
total=0
for p in sorted(glob.glob(os.path.join(md,"*barcodes.tsv.gz"))):
    with gzip.open(p,"rt") as f: n=sum(1 for _ in f)
    total+=n; print(os.path.basename(p), n)
print("MOUSE total cells (barcodes):",total)

# 2) download TCGA-CDR Supplemental Table S1
outdir=os.path.join(ROOT,"data","TCGA_CDR"); os.makedirs(outdir,exist_ok=True)
dst=os.path.join(outdir,"TCGA-CDR-SupplementalTableS1.xlsx")
cands=[
 "https://tcga-pancan-atlas-hub.s3.us-east-1.amazonaws.com/download/TCGA-CDR-SupplementalTableS1.xlsx",
 "https://pancanatlas.xenahubs.net/download/TCGA-CDR-SupplementalTableS1.xlsx"]
if not os.path.exists(dst):
    for u in cands:
        try:
            req=urllib.request.Request(u)
            with urllib.request.urlopen(req,context=ctx,timeout=120) as r, open(dst+".tmp","wb") as f:
                while True:
                    c=r.read(1024*1024)
                    if not c: break
                    f.write(c)
            os.replace(dst+".tmp",dst); print("downloaded CDR from",u); break
        except Exception as e: print("fail",u,repr(e))
print("CDR file:",os.path.exists(dst),os.path.getsize(dst) if os.path.exists(dst) else "")
print("download date:",datetime.date.today().isoformat())
