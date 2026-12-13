# -*- coding: utf-8 -*-
import os, time, urllib.request, ssl, concurrent.futures, datetime
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,"data","GSE125449"); os.makedirs(OUT,exist_ok=True)
BLOCK=1024*1024; WORKERS=8
base="https://ftp.ncbi.nlm.nih.gov/geo/series/GSE125nnn/GSE125449/suppl/"
files=["GSE125449_Set1_barcodes.tsv.gz","GSE125449_Set1_genes.tsv.gz","GSE125449_Set1_samples.txt.gz",
 "GSE125449_Set2_barcodes.tsv.gz","GSE125449_Set2_genes.tsv.gz","GSE125449_Set2_samples.txt.gz",
 "GSE125449_Set1_matrix.mtx.gz","GSE125449_Set2_matrix.mtx.gz"]

def head_size(u):
    for _ in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,method="HEAD"),context=ctx,timeout=45) as r:
                return int(r.headers["Content-Length"])
        except Exception: time.sleep(3)
    raise RuntimeError("HEAD fail "+u)

def block_job(u,bpath,start,end):
    exp=end-start+1
    if os.path.exists(bpath) and os.path.getsize(bpath)==exp: return "skip"
    tmp=bpath+".tmp"
    for a in range(12):
        try:
            req=urllib.request.Request(u); req.add_header("Range",f"bytes={start}-{end}")
            with urllib.request.urlopen(req,context=ctx,timeout=60) as r:
                if r.status!=206: raise RuntimeError("no 206")
                with open(tmp,"wb") as f:
                    while True:
                        c=r.read(65536)
                        if not c: break
                        f.write(c)
            if os.path.getsize(tmp)==exp: os.replace(tmp,bpath); return "ok"
        except Exception: time.sleep(min(2+a,8))
    return "FAIL"

meta=[]; tasks=[]
for fn in files:
    dst=os.path.join(OUT,fn); size=head_size(base+fn)
    bdir=dst+".blocks"; os.makedirs(bdir,exist_ok=True)
    meta.append((fn,dst,bdir,size)); pos=0; bi=0
    while pos<size:
        e=min(pos+BLOCK,size)-1; tasks.append((base+fn,os.path.join(bdir,f"b{bi:05d}"),pos,e)); pos=e+1; bi+=1
print("total blocks:",len(tasks),flush=True)
fails=0; dn=0
with concurrent.futures.ThreadPoolExecutor(WORKERS) as ex:
    for fut in [ex.submit(block_job,*t) for t in tasks]:
        if fut.result()=="FAIL": fails+=1
        dn+=1
        if dn%10==0: print(dn,"/",len(tasks),flush=True)
for fn,dst,bdir,size in meta:
    nb=(size+BLOCK-1)//BLOCK; names=[f"b{i:05d}" for i in range(nb)]
    ok=nb>0 and all(os.path.exists(os.path.join(bdir,n)) and os.path.getsize(os.path.join(bdir,n))>0 for n in names)
    if ok:
        with open(dst,"wb") as out:
            for n in names:
                with open(os.path.join(bdir,n),"rb") as f:
                    while True:
                        c=f.read(1024*1024)
                        if not c: break
                        out.write(c)
        if os.path.getsize(dst)==size:
            for n in names: os.remove(os.path.join(bdir,n))
            os.rmdir(bdir); print("merged",fn,size)
        else: print("MISMATCH",fn)
    else: print("INCOMPLETE",fn)
print("GSE125449 DONE fails:",fails,"date:",datetime.date.today().isoformat(),flush=True)
