# -*- coding: utf-8 -*-
"""Region query over a remote tabix-indexed summary-stat file (EBI schema)."""
from remote_tabix import reg2bins, _http_range, bgzf_decompress


def eqtl_query(url, idx, chrom, beg, end, pos_col=2):
    names = [n for n in idx["names"] if n]
    if chrom in names:
        rid = names.index(chrom)
    else:
        cand = [n for n in names if n.lstrip("chr") == chrom.lstrip("chr")]
        if not cand:
            raise RuntimeError(f"chrom {chrom} not in index")
        rid = names.index(cand[0])
    ref = idx["refs"][rid]
    ii = (beg - 1) >> 14
    ioff = ref["intv"][min(ii, len(ref["intv"]) - 1)] if ref["intv"] else 0
    spans = []
    for bn in reg2bins(beg, end):
        for cb, ce in ref["bins"].get(bn, []):
            if ce >= ioff:
                spans.append((cb, ce))
    if not spans:
        return []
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
    out = []
    for lo, hi in merged:
        data = _http_range(url, lo, hi)
        txt = bgzf_decompress(data).decode("utf-8", "replace")
        for ln in txt.splitlines():
            if not ln or ln.startswith("#") or ln.startswith("molecular_trait_id"):
                continue
            c = ln.split("\t")
            try:
                p = int(c[pos_col])
            except Exception:
                continue
            if beg <= p < end:
                out.append(ln)
    return out
