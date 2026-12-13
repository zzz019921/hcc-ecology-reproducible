# -*- coding: utf-8 -*-
import os, urllib.request, ssl, datetime
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
outdir=os.path.join(ROOT,"data","TCGA_CDR"); os.makedirs(outdir,exist_ok=True)
dst=os.path.join(outdir,"TCGA-CDR-SupplementalTableS1.xlsx")
u="https://api.gdc.cancer.gov/data/1b5f413e-a8d1-4d10-92eb-7c4ae739ed81"
if not os.path.exists(dst):
    req=urllib.request.Request(u)
    with urllib.request.urlopen(req,context=ctx,timeout=120) as r, open(dst+".tmp","wb") as f:
        while True:
            c=r.read(1024*1024)
            if not c: break
            f.write(c)
    os.replace(dst+".tmp",dst)
print("CDR bytes:",os.path.getsize(dst),"date:",datetime.date.today().isoformat())

import pandas as pd
xl=pd.ExcelFile(dst); print("sheets:",xl.sheet_names)
df=xl.parse(xl.sheet_names[0])
print("columns:",list(df.columns))
lihc=df[df["cohort"].astype(str).str.upper()=="LIHC"].copy()
print("LIHC rows:",len(lihc))
print("PFI value counts:\n", lihc["PFI"].value_counts(dropna=False))
print("PFI missing:", lihc["PFI"].isna().sum())
ev=int((lihc.PFI==1).sum()); cen=int((lihc.PFI==0).sum())
print("LIHC PFI events:",ev," censored:",cen," total:",ev+cen)
print("PFI.time range:", lihc["PFI.time"].min(), lihc["PFI.time"].max())
# distinct patients
print("distinct patients:", lihc["bcr_patient_barcode"].nunique() if "bcr_patient_barcode" in lihc else "NA")
