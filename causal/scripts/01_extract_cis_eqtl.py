# -*- coding: utf-8 -*-
"""Extract cis-eQTL summary statistics for target genes from GTEx Liver (QTD000266).

Data are fetched remotely over HTTP range using a tabix index; no full download
of the nominal summary file is required. Outputs one TSV per gene containing the
rows whose molecular_trait_id matches the gene (its own cis-eQTL associations).
"""
import os, sys
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from remote_tabix import parse_tbi  # noqa: E402

# eqtl_query with position column index 2 (EBI schema)
from eqtl_query import eqtl_query  # noqa: E402

TBI = os.path.join(ROOT, "data", "QTD000266.all.tsv.gz.tbi")
URL_ALL = ("https://ftp.ebi.ac.uk/pub/databases/spot/eQTL/sumstats/"
           "QTS000015/QTD000266/QTD000266.all.tsv.gz")
WINDOW = 1_000_000

GENES = {
    "FABP5":   ("ENSG00000164687", "8",  81_280_267, 81_285_731),
    "LCN2":    ("ENSG00000148346", "9", 128_149_071, 128_153_454),
    "SLC7A11": ("ENSG00000151012", "4", 138_164_097, 138_242_541),
    "GPX4":    ("ENSG00000167468", "19",  1_103_982,  1_106_791),
}

COLS = ["molecular_trait_id", "chromosome", "position", "ref", "alt",
        "variant", "ma_samples", "maf", "pvalue", "beta", "se", "type",
        "ac", "an", "r2", "molecular_trait_object_id", "gene_id",
        "median_tpm", "rsid"]


def main():
    idx = parse_tbi(TBI)
    outdir = os.path.join(ROOT, "data", "cis_eqtl")
    os.makedirs(outdir, exist_ok=True)
    summary = []
    for sym, (gid, chrom, gstart, gend) in GENES.items():
        beg = max(1, gstart - WINDOW)
        end = gend + WINDOW
        rows = eqtl_query(URL_ALL, idx, chrom, beg, end, pos_col=2)
        df = pd.DataFrame([r.split("\t") for r in rows], columns=COLS)
        for c in ["position", "pvalue", "beta", "se", "maf", "ma_samples", "an"]:
            df[c] = pd.to_numeric(df[c], errors="coerce")
        own = df[df["molecular_trait_id"] == gid].copy()
        own = own.drop_duplicates(subset=["variant"]).sort_values("pvalue")
        fpath = os.path.join(outdir, f"{sym}_cis_eQTL.tsv")
        own.to_csv(fpath, sep="\t", index=False)
        n_sig = int((own.pvalue < 5e-8).sum())
        lead = own.iloc[0]
        summary.append({
            "gene": sym, "n_cis_snp": len(own),
            "n_p_lt_5e-8": n_sig,
            "lead_rsid": lead.rsid, "lead_p": lead.pvalue,
            "lead_beta": lead.beta, "lead_se": lead.se,
        })
        print(f"{sym:8s} n_snp={len(own):6d} n_p<5e-8={n_sig:4d} "
              f"lead={lead.rsid} p={lead.pvalue:.2e} beta={lead.beta:.3f} se={lead.se:.3f}")
    pd.DataFrame(summary).to_csv(
        os.path.join(ROOT, "results", "cis_eqtl_summary.tsv"),
        sep="\t", index=False)


if __name__ == "__main__":
    main()
