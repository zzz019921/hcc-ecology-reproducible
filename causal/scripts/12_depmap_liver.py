# -*- coding: utf-8 -*-
"""Extract DepMap CRISPR gene-effect for the four anchor genes in liver/HCC lines.

Data are pulled live from the Open Targets GraphQL API (DepMap/Project Score
source), filtered to the liver tissue, and summarised with the standard
gene-effect dependency cutoff of -0.5.
"""
import json
import os
import urllib.request
import urllib.error

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
os.makedirs(RES, exist_ok=True)

URL = "https://api.platform.opentargets.org/api/v4/graphql"
GENES = {
    "FABP5": "ENSG00000164687",
    "LCN2": "ENSG00000148346",
    "SLC7A11": "ENSG00000151012",
    "GPX4": "ENSG00000167468",
}
DEP_CUTOFF = -0.5

QUERY = """
query ($id: String!) {
  target(ensemblId: $id) {
    approvedSymbol
    isEssential
    depMapEssentiality {
      tissueId
      tissueName
      screens {
        depmapId
        cellLineName
        geneEffect
        expression
      }
    }
  }
}
"""


def gql(variables):
    payload = json.dumps({"query": QUERY, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(URL, data=payload,
                                 headers={"Content-Type": "application/json"},
                                 method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, e.read().decode("utf-8", "replace"))
        raise


def main():
    detail_rows = []
    summary_rows = []
    all_tissues = set()
    for symbol, ens in GENES.items():
        data = gql({"id": ens})["data"]["target"]
        liver_screens = []
        for block in data["depMapEssentiality"]:
            all_tissues.add(block["tissueName"])
            if block["tissueName"].lower() == "liver":
                liver_screens.extend(block["screens"])
        effects = np.array([s["geneEffect"] for s in liver_screens], dtype=float)
        for s in liver_screens:
            detail_rows.append([symbol, s["depmapId"], s["cellLineName"],
                                s["geneEffect"], s["expression"],
                                int(s["geneEffect"] < DEP_CUTOFF)])
        n = len(effects)
        if n == 0:
            summary_rows.append([symbol, int(bool(data["isEssential"])),
                                 0, "NA", "NA", "NA", "NA", 0, "NA"])
            continue
        n_dep = int((effects < DEP_CUTOFF).sum())
        summary_rows.append([
            symbol,
            int(bool(data["isEssential"])),
            n,
            round(float(effects.mean()), 4),
            round(float(np.median(effects)), 4),
            round(float(effects.min()), 4),
            round(float(effects.max()), 4),
            n_dep,
            round(n_dep / n, 3),
        ])

    with open(os.path.join(RES, "depmap_liver_detail.tsv"), "w", encoding="utf-8") as f:
        f.write("gene\tdepmapId\tcellLine\tgeneEffect\texpression\tdependent\n")
        for r in detail_rows:
            f.write("\t".join(str(x) for x in r) + "\n")

    with open(os.path.join(RES, "depmap_liver_summary.tsv"), "w", encoding="utf-8") as f:
        f.write("gene\tpanEssential\tn_liver_lines\tmeanGeneEffect\tmedianGeneEffect\tmin\tmax\tn_dependent\tfrac_dependent\n")
        for r in summary_rows:
            f.write("\t".join(str(x) for x in r) + "\n")

    print("tissues observed:", sorted(all_tissues))
    print("\n".join("\t".join(str(x) for x in r) for r in summary_rows))


if __name__ == "__main__":
    main()
