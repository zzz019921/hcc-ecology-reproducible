# -*- coding: utf-8 -*-
import os, time, urllib.request, ssl, concurrent.futures
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
OUT=r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\data\GSE232182"
os.makedirs(OUT,exist_ok=True)
BLOCK=1024*1024; WORKERS=8
samples=[
 ("GSM7317506","15M_Control"),("GSM7317507","15M_CD-HFD_LowAFP"),
 ("GSM7317508","15M_CD-HFD_HighAFP"),("GSM7317509","15M_HCC")]

def url_of(gsm,fn):
    return f"https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM7317nnn/{gsm}/suppl/{fn}"

def direct(gsm,fn):
    dst=os.path.join(OUT,fn)
    if os.path.exists(dst): return fn+" skip"
    for a in range(10):
        try:
            with urllib.request.urlopen(url_of(gsm,fn),context=ctx,timeout=60) as r, open(dst+".tmp","wb") as f:
                while True:
                    c=r.read(65536)
                    if not c: break
                    f.write(c)
            os.replace(dst+".tmp",dst); return fn+" ok"
        except Exception: time.sleep(min(2+a,8))
    return fn+" FAIL"

# small files first
with concurrent.futures.ThreadPoolExecutor(8) as ex:
    futs=[]
    for gsm,name in samples:
        for suf in ["barcodes.tsv.gz","features.tsv.gz"]:
            fn=f"{gsm}_{name}_{suf}"; futs.append(ex.submit(direct,gsm,fn))
    for f in futs: print(f.result())

# matrix block download
def head_size(u):
    for _ in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,method="HEAD"),context=ctx,timeout=45) as r:
                return int(r.headers["Content-Length"])
        except Exception: time.sleep(3)
    raise RuntimeError("HEAD fail")

def block_job(u,bpath,start,end):
    exp=end-start+1
    if os.path.exists(bpath) and os.path.getsize(bpath)==exp: return "skip"
    tmp=bpath+".tmp"
    for a in range(12):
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

tasks=[]; meta=[]
for gsm,name in samples:
    fn=f"{gsm}_{name}_matrix.mtx.gz"; dst=os.path.join(OUT,fn)
    if os.path.exists(dst): print(fn,"complete"); continue
    size=head_size(url_of(gsm,fn)); bdir=dst+".blocks"; os.makedirs(bdir,exist_ok=True)
    meta.append((fn,dst,bdir,size)); pos=0; bi=0
    while pos<size:
        e=min(pos+BLOCK,size)-1; tasks.append((url_of(gsm,fn),os.path.join(bdir,f"b{bi:05d}"),pos,e)); pos=e+1; bi+=1
print("matrix blocks:",len(tasks),flush=True)
fails=0; dn=0
with concurrent.futures.ThreadPoolExecutor(WORKERS) as ex:
    for fut in [ex.submit(block_job,*t) for t in tasks]:
        if fut.result()=="FAIL": fails+=1
        dn+=1
        if dn%25==0: print(dn,"/",len(tasks),flush=True)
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
print("MOUSE DOWNLOAD DONE fails:",fails,flush=True)
