import struct, gzip, zlib, time, requests

HDR = {"User-Agent": "Mozilla/5.0"}

def parse_tbi(path):
    with open(path, "rb") as f:
        b = f.read()
    if b[0:2] == b"\x1f\x8b":
        b = gzip.decompress(b)
    magic = b[0:4]
    if magic != b"TBI\x01":
        raise RuntimeError(f"bad TBI magic {magic}")
    n_ref, preset, sc, bc, ec, meta, skip, l_nm = struct.unpack_from("<8i", b, 4)
    names = b[36:36 + l_nm].decode("utf-8", "replace").split("\x00")
    pos = 36 + l_nm
    refs = []
    for _ in range(n_ref):
        n_bin = struct.unpack_from("<i", b, pos)[0]; pos += 4
        bins = {}
        for _ in range(n_bin):
            bin_id, n_chunk = struct.unpack_from("<Ii", b, pos); pos += 8
            chunks = []
            for _ in range(n_chunk):
                cb, ce = struct.unpack_from("<QQ", b, pos); pos += 16
                chunks.append((cb, ce))
            bins[bin_id] = chunks
        n_intv = struct.unpack_from("<i", b, pos)[0]; pos += 4
        intv = list(struct.unpack_from("<%dQ" % n_intv, b, pos)); pos += 8 * n_intv
        refs.append({"bins": bins, "intv": intv})
    return {"names": names, "refs": refs}

def reg2bins(beg, end):
    bins = [0]
    end -= 1
    for lo, sh in [(1, 26), (9, 23), (73, 20), (585, 17), (4681, 14)]:
        for k in range(lo + (beg >> sh), lo + (end >> sh) + 1):
            bins.append(k)
    return bins

def _http_range(url, lo, hi, retries=5):
    # inclusive lo, exclusive hi; retry through transient TLS/connect failures
    last = None
    for k in range(retries):
        try:
            r = requests.get(url, headers={**HDR, "Range": f"bytes={lo}-{hi-1}"},
                             timeout=120)
            if r.status_code not in (200, 206):
                raise RuntimeError(f"range {lo}-{hi} status {r.status_code}")
            return r.content
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 * (k + 1))
    raise last

def bgzf_decompress(data):
    out = []
    i, n = 0, len(data)
    while i + 18 <= n:
        if data[i:i + 4] != b"\x1f\x8b\x08\x04":
            j = data.find(b"\x1f\x8b\x08\x04", i)
            if j < 0:
                break
            i = j
        xlen = struct.unpack_from("<H", data, i + 10)[0]
        p, end_extra, bsize = i + 12, i + 12 + xlen, None
        while p + 4 <= end_extra:
            si1, si2 = data[p], data[p + 1]
            slen = struct.unpack_from("<H", data, p + 2)[0]
            if si1 == 66 and si2 == 67:
                bsize = struct.unpack_from("<H", data, p + 4)[0]
            p += 4 + slen
        if bsize is None:
            break
        total = bsize + 1
        if i + total > n:
            break
        out.append(zlib.decompress(data[i:i + total], 31))
        i += total
    return b"".join(out)

def query(url, idx, chrom, beg, end):
    # resolve ref
    names = [n for n in idx["names"] if n]
    if chrom in names:
        rid = names.index(chrom)
    else:
        cand = [n for n in names if n.lstrip("chr") == chrom.lstrip("chr")]
        if not cand:
            raise RuntimeError(f"chrom {chrom} not in {names[:6]}... total {len(names)}")
        rid = names.index(cand[0])
    ref = idx["refs"][rid]
    # linear index lower bound
    ii = (beg - 1) >> 14
    ioff = ref["intv"][min(ii, len(ref["intv"]) - 1)] if ref["intv"] else 0
    # collect chunks
    spans = []
    for bn in reg2bins(beg, end):
        for cb, ce in ref["bins"].get(bn, []):
            if ce >= ioff:
                spans.append((cb, ce))
    if not spans:
        return []
    # merge byte ranges (compressed offsets = v>>16)
    byte_ranges = []
    for cb, ce in spans:
        blo = cb >> 16
        bhi = (ce >> 16) + (1 if (ce & 0xffff) else 0)
        byte_ranges.append([blo, bhi])
    byte_ranges.sort()
    merged = []
    for lo, hi in byte_ranges:
        if merged and lo <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    lines = []
    for lo, hi in merged:
        data = _http_range(url, lo, hi)
        txt = bgzf_decompress(data).decode("utf-8", "replace")
        for ln in txt.splitlines():
            if not ln or ln.startswith("#"):
                continue
            lines.append(ln)
    # final coordinate filter (tabix chunks may over-fetch adjacent region)
    out = []
    for ln in lines:
        c = ln.split("\t")
        try:
            p = int(c[1])
        except Exception:
            continue
        if beg <= p < end:
            out.append(ln)
    return out

if __name__ == "__main__":
    tbi = r"C:\Users\26476\Doubao\chats\2026-11-23\new-chat\tbi\LECT2_exposure.tbi"
    idx = parse_tbi(tbi)
    nm = [n for n in idx["names"] if n]
    print("n_ref", len(nm), "first names:", nm[:8])
    url = "http://ftp.ebi.ac.uk/pub/databases/gwas/summary_statistics/GCST90469001-GCST90470000/GCST90469751/harmonised/GCST90469751.h.tsv.gz"
    rows = query(url, idx, "5", 135_000_000, 137_500_000)
    print("rows in window:", len(rows))
    for r in rows[:5]:
        print(r)
