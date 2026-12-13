# -*- coding: utf-8 -*-
import os, time, urllib.request, ssl, concurrent.futures, datetime
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.path.join(ROOT,"data","TCGA_LIHC"); os.makedirs(OUT,exist_ok=True)
BLOCK=1024*1024; WORKERS=8
u="https://gdc.xenahubs.net/download/TCGA-LIHC.star_counts.tsv.gz"
dst=os.path.join(OUT,"TCGA-LIHC.star_counts.tsv.gz"); size=40827323
bdir=dst+".blocks"; os.makedirs(bdir,exist_ok=True)

def block_job(bpath,start,end):
    exp=end-start+1
    if os.path.exists(bpath) and os.path.getsize(bpath)==exp: return "skip"
    tmp=bpath+".tmp"
    for a in range(15):
        try:
            req=urllib.request.Request(u); req.add_header("Range",f"bytes={start}-{end}")
            with urllib.request.urlopen(req,context=ctx,timeout=60) as r:
                if r.status!=206: raise RuntimeError()
                with open(tmp,"wb") as f:
                    while True:
                        c=r.read(65536)
                        if not c: break
                        f.write(c)
            if os.path.getsize(tmp)==exp: os.replace(tmp,bpath); return "ok"
        except Exception: time.sleep(min(2+a,8))
    return "FAIL"

tasks=[]; pos=0; bi=0
while pos<size:
    e=min(pos+BLOCK,size)-1; tasks.append((os.path.join(bdir,f"b{bi:05d}"),pos,e)); pos=e+1; bi+=1
print("blocks:",len(tasks),flush=True)
fails=0
with concurrent.futures.ThreadPoolExecutor(WORKERS) as ex:
    for i,fut in enumerate([ex.submit(block_job,*t) for t in tasks]):
        if fut.result()=="FAIL": fails+=1
        if (i+1)%8==0: print(i+1,"/",len(tasks),flush=True)
nb=(size+BLOCK-1)//BLOCK; names=[f"b{i:05d}" for i in range(nb)]
ok=all(os.path.exists(os.path.join(bdir,n)) and os.path.getsize(os.path.join(bdir,n))>0 for n in names)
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
        os.rmdir(bdir); print("merged",size)
print("TCGA DONE fails:",fails,"date:",datetime.date.today().isoformat(),flush=True)
