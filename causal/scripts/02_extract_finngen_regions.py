# -*- coding: utf-8 -*-
"""Single streaming pass over FinnGen R12 HCC GWAS to keep target cis regions.

The FinnGen file has no local tabix index, so we scan the (background) gzip
once and retain rows whose chromosome/position fall inside any gene's cis
window (gene +/- 1 Mb). One TSV per gene is written.
"""
import os, gzip, time
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

FINNGEN = r"C:\Users\26476\Doubao\chats\2026-12-01\new-chat\data\gwas\finngen_R12_HCC.gz"
WINDOW = 1_000_000

GENES = {
    "FABP5":   ("8",  81_280_267, 81_285_731),
    "LCN2":    ("9", 128_149_071, 128_153_454),
    "SLC7A11": ("4", 138_164_097, 138_242_541),
    "GPX4":    ("19",  1_103_982,  1_106_791),
}

HEADER = ["chrom", "pos", "ref", "alt", "rsids", "nearest_genes", "pval",
          "mlogp", "beta", "sebeta", "af_alt", "af_alt_cases",
          "af_alt_controls"]


def main():
    regions = {}
    for sym, (chrom, gs, ge) in GENES.items():
        regions[sym] = (chrom, max(1, gs - WINDOW), ge + WINDOW)
    # index windows by chromosome for fast lookup
    by_chrom = {}
    for sym, (chrom, lo, hi) in regions.items():
        by_chrom.setdefault(chrom, []).append((sym, lo, hi))

    kept = {sym: [] for sym in GENES}
    t0 = time.time()
    n = 0
    with gzip.open(FINNGEN, "rt", encoding="utf-8") as fh:
        header = fh.readline()
        for line in fh:
            n += 1
            if n % 5_000_000 == 0:
                print(f"scanned {n:,} rows, elapsed {time.time()-t0:.0f}s", flush=True)
            first_tab = line.find("\t")
            chrom = line[:first_tab]
            wins = by_chrom.get(chrom)
            if not wins:
                continue
            # find position
            rest = line[first_tab + 1:]
            pos = int(rest[:rest.find("\t")])
            for sym, lo, hi in wins:
                if lo <= pos <= hi:
                    kept[sym].append(line.rstrip("\n").split("\t"))
                    break

    outdir = os.path.join(ROOT, "data", "finngen_regions")
    os.makedirs(outdir, exist_ok=True)
    for sym, rows in kept.items():
        df = pd.DataFrame(rows, columns=HEADER)
        for c in ["pos", "pval", "beta", "sebeta", "af_alt"]:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        fpath = os.path.join(outdir, f"{sym}_finngen.tsv")
        df.to_csv(fpath, sep="\t", index=False)
        print(f"{sym:8s} kept {len(df):6d} GWAS variants, min p={df.pval.min():.2e}")
    print(f"done; total scanned {n:,} in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
