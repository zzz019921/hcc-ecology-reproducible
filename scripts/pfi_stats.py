# -*- coding: utf-8 -*-
import os, pandas as pd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dst=os.path.join(ROOT,"data","TCGA_CDR","TCGA-CDR-SupplementalTableS1.xlsx")
df=pd.read_excel(dst,sheet_name="TCGA-CDR")
print("type values sample:", sorted(df["type"].dropna().unique())[:10])
lihc=df[df["type"].astype(str).str.upper()=="LIHC"].copy()
print("LIHC rows:",len(lihc))
print("PFI counts:\n", lihc["PFI"].value_counts(dropna=False).to_string())
ev=int((lihc.PFI==1).sum()); cen=int((lihc.PFI==0).sum())
print("LIHC PFI events:",ev," censored:",cen," total:",ev+cen)
print("distinct patients:", lihc["bcr_patient_barcode"].nunique())
print("PFI.time days min/max:", float(lihc["PFI.time"].min()), float(lihc["PFI.time"].max()))
# event composition for PFI=1 (new tumor event / death)
print("vital among PFI=1:\n", lihc.loc[lihc.PFI==1,"vital_status"].value_counts().to_string())
# other endpoints for context
for k in ["OS","DSS","DFI"]:
    print(k,"events:",int((lihc[k]==1).sum()),"cens:",int((lihc[k]==0).sum()),"NA:",int(lihc[k].isna().sum()))
