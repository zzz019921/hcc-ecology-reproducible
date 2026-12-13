# -*- coding: utf-8 -*-
import os, gzip, pandas as pd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# CDR LIHC
cdr=pd.read_excel(os.path.join(ROOT,"data","TCGA_CDR","TCGA-CDR-SupplementalTableS1.xlsx"),sheet_name="TCGA-CDR")
lihc=cdr[cdr["type"].astype(str).str.upper()=="LIHC"].copy()
# primary tumor patients from star_counts matrix
f=os.path.join(ROOT,"data","TCGA_LIHC","TCGA-LIHC.star_counts.tsv.gz")
with gzip.open(f,"rt") as fh:
    header=fh.readline().rstrip().split("\t")[1:]
rna_patients=set("-".join(x.split("-")[:3]) for x in header if x.split("-")[3][:2]=="01")
cdr_patients=set(lihc["bcr_patient_barcode"])
inter=cdr_patients & rna_patients
print("CDR LIHC patients:",len(cdr_patients))
print("star_counts primary patients:",len(rna_patients))
print("intersection:",len(inter))
sub=lihc[lihc["bcr_patient_barcode"].isin(inter)]
print("intersection PFI events:",int((sub.PFI==1).sum())," censored:",int((sub.PFI==0).sum()))
no_rna=sorted(cdr_patients - rna_patients)
print("CDR patients WITHOUT RNA-seq (",len(no_rna),"):")
for p in no_rna: print("  ",p)
out=os.path.join(ROOT,"results","pfi_intersection_output.txt")
