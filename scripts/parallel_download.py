# -*- coding: utf-8 -*-
import os, time, urllib.request, ssl, concurrent.futures, csv, datetime

ctx = ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
OUTDIR = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\data\GSE281759"
LOG = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\data\download_log.csv"
BLOCK = 1024 * 1024
MAX_WORKERS = 8

samples = [
    ("GSM8627601","A009N"),("GSM8627602","A009T1"),("GSM8627603","A009T2"),
    ("GSM8627604","A009T3"),("GSM8627605","A009T4"),("GSM8627606","A009T5"),
    ("GSM8627607","B0013T1"),("GSM8627608","B0013T2"),("GSM8627609","B0013T3"),
    ("GSM8627610","B0013T4"),("GSM8627611","B013T5"),
    ("GSM8627612","C004T1P"),("GSM8627613","C004T1R"),
    ("GSM8627614","C008T1"),("GSM8627615","C008T2"),
    ("GSM8627616","C008T3"),("GSM8627617","C008T4"),
]

def head_size(url):
    for _ in range(6):
        try:
            req=urllib.request.Request(url,method="HEAD")
            with urllib.request.urlopen(req,context=ctx,timeout=45) as r:
                return int(r.headers["Content-Length"])
        except Exception:
            time.sleep(3)
    raise RuntimeError("HEAD failed "+url)

def block_job(url,bpath,start,end):
    expected=end-start+1
    if os.path.exists(bpath) and os.path.getsize(bpath)==expected:
        return "skip"
    tmp=bpath+".tmp"
    for attempt in range(12):
        try:
            req=urllib.request.Request(url); req.add_header("Range",f"bytes={start}-{end}")
            with urllib.request.urlopen(req,context=ctx,timeout=60) as r:
                if r.status!=206: raise RuntimeError("not 206")
                with open(tmp,"wb") as f:
                    while True:
                        c=r.read(65536)
                        if not c: break
                        f.write(c)
            if os.path.getsize(tmp)==expected:
                os.replace(tmp,bpath); return "ok"
        except Exception:
            time.sleep(min(2+attempt,8))
    if os.path.exists(tmp):
        try: os.remove(tmp)
        except OSError: pass
    return "FAIL"

block_tasks=[]; files_meta=[]
for gsm,region in samples:
    url=f"https://ftp.ncbi.nlm.nih.gov/geo/samples/GSM8627nnn/{gsm}/suppl/{gsm}_{region}_matrix.mtx.gz"
    dst=os.path.join(OUTDIR,f"{region}_matrix.mtx.gz")
    if os.path.exists(dst):
        print(region,"complete"); continue
    size=head_size(url); bdir=dst+".blocks"; os.makedirs(bdir,exist_ok=True)
    files_meta.append((region,dst,bdir,size)); pos=0; bi=0
    while pos<size:
        e=min(pos+BLOCK,size)-1
        block_tasks.append((url,os.path.join(bdir,f"b{bi:05d}"),pos,e))
        pos=e+1; bi+=1

print("files:",len(files_meta),"blocks:",len(block_tasks),flush=True)
fails=[]; done_n=0
with concurrent.futures.ThreadPoolExecutor(MAX_WORKERS) as ex:
    futs=[ex.submit(block_job,*t) for t in block_tasks]
    for fut in concurrent.futures.as_completed(futs):
        st=fut.result(); done_n+=1
        if st=="FAIL": fails.append(done_n)
        if done_n%25==0: print(f"{done_n}/{len(block_tasks)} blocks",flush=True)

rows=[]
for region,dst,bdir,size in files_meta:
    nblocks=(size+BLOCK-1)//BLOCK
    names=[f"b{i:05d}" for i in range(nblocks)]
    ok = nblocks>0 and all(os.path.exists(os.path.join(bdir,n)) and
            os.path.getsize(os.path.join(bdir,n))>0 for n in names)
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
            os.rmdir(bdir); rows.append([datetime.date.today().isoformat(),region,size])
            print("merged",region,size,flush=True)
        else: print("SIZE MISMATCH",region,flush=True)
    else: print("INCOMPLETE",region,flush=True)

new=not(os.path.exists(LOG))
with open(LOG,"a",newline="",encoding="utf-8") as fh:
    w=csv.writer(fh)
    if new: w.writerow(["access_date","region","bytes"])
    w.writerows(rows)
print("FAILS:",len(fails)); print("DONE",flush=True)
