# -*- coding: utf-8 -*-
"""Sensitivity 1: within-region normalisation.

Instead of one global percentile rank across all 27,224 spots, each gene is
ranked independently inside every region before multi-gene programs are formed.
We then check (i) spot-level concordance of the two scoring schemes and
(ii) whether the spatial autocorrelation (Moran's I, same k=6 graph) changes.
"""
import os
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import sens_common as sc

OUT = sc.SENS_OUT

print("building pooled log-normalised expression ...")
big = sc.build_big()
print("tissue spots:", len(big))
g = sc.add_program_scores(big, "global")
w = sc.add_program_scores(big, "within")

spot_rows = []
moran_rows = []
for region in sc.META:
    sg = g[g.region == region].reset_index(drop=True)
    sw = w[w.region == region].reset_index(drop=True)
    coords = sg[["x", "y"]].values
    for pname in sc.PROGRAM_NAMES:
        r, _ = spearmanr(sw[pname].values, sg[pname].values)
        spot_rows.append({"region": region, "program": pname,
                          "spearman_r": r, "n_spots": len(sg)})
        mi_w = sc.moran_full(sw[pname].values, coords, k=6)
        mi_g = sc.moran_full(sg[pname].values, coords, k=6)
        moran_rows.append({
            "region": region, "program": pname,
            "within_moranI": mi_w["moranI"], "within_p": mi_w["moran_p"],
            "global_moranI": mi_g["moranI"], "global_p": mi_g["moran_p"]})
    print("done", region)

spot_df = pd.DataFrame(spot_rows)
moran_df = pd.DataFrame(moran_rows)
spot_df.to_csv(os.path.join(OUT, "sens1_spot_spearman.csv"), index=False)
moran_df.to_csv(os.path.join(OUT, "sens1_moran_comparison.csv"), index=False)

# aggregate diagnostics
moran_df["moran_abs_diff"] = (moran_df.within_moranI - moran_df.global_moranI).abs()
summary = {
    "n_region_program_pairs": len(moran_df),
    "spot_spearman_median": float(spot_df.spearman_r.median()),
    "spot_spearman_min": float(spot_df.spearman_r.min()),
    "moran_within_median": float(moran_df.within_moranI.median()),
    "moran_global_median": float(moran_df.global_moranI.median()),
    "moran_abs_diff_median": float(moran_df.moran_abs_diff.median()),
    "moran_abs_diff_max": float(moran_df.moran_abs_diff.max()),
    "sign_agreement": float(np.mean(np.sign(moran_df.within_moranI)
                                    == np.sign(moran_df.global_moranI))),
}
with open(os.path.join(OUT, "sens1_summary.txt"), "w", encoding="utf-8") as fh:
    for k, v in summary.items():
        fh.write(f"{k}: {v}\n")
        print(f"{k}: {v}")
print("SENS1 SAVED")
